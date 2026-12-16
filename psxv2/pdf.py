"""PDF text-only ingestion. Native objects are never saved back to the input."""
from __future__ import annotations

import io
from functools import lru_cache

import numpy as np
import pymupdf as fitz
from pdfminer.high_level import extract_text

from .artifacts import sha
from .ir import Builder
from .screen import norm


@lru_cache(maxsize=1)
def _ocr():
    from rapidocr_onnxruntime import RapidOCR
    return RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)


def _coords(values):
    return [round(float(z), 4) for z in values]


def _visible_pixels(page, scale, max_pixels):
    if page.rect.width * page.rect.height * scale ** 2 > max_pixels:
        raise ValueError("Raster quota")
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csRGB,
                          alpha=False, annots=True)
    if pix.width * pix.height > max_pixels:
        raise ValueError("Raster quota")
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)


def parse_pdf(raw: bytes, *, include_aux=False, ocr_engine=None, raster_all=False):
    """Consumer T is native glyph runs plus OCR on image-bearing pages.

    Optional auxiliary fields are opt-in. Hidden-only metadata cannot be
    silently promoted to the LLM. For OCR the mapping is diagnostic only.
    """
    b = Builder("P", raw)
    if not raw.startswith(b"%PDF"):
        raise ValueError("Not a PDF")
    scale = 150 / 72
    remaining = 100_000_000
    pages = []
    with fitz.open(stream=raw, filetype="pdf") as doc:
        if doc.needs_pass or not 0 < len(doc) <= 20:
            raise ValueError("Unsupported or encrypted PDF")
        if doc.is_repaired:
            b.failures.append("repaired_input")
        if doc.embfile_count():
            b.failures.append("unsupported_embedded_objects")
        for pno, page in enumerate(doc):
            secondary = extract_text(io.BytesIO(raw), page_numbers=[pno], maxpages=1)
            counterpart = norm(secondary)
            crop = page.rect * page.derotation_matrix
            trace = page.get_texttrace()
            drawings = page.get_bboxlog(layers=True)
            if len(trace) > 50000 or len(drawings) > 100000:
                raise ValueError("Object quota")
            primary, unmatched, hidden = [], 0, 0
            images = page.get_image_info()
            needs_raster = bool(images) or raster_all
            location = {"page": pno + 1, "page_xref": page.xref, "rotation": page.rotation,
                        "crop": _coords(page.cropbox), "media": _coords(page.mediabox),
                        "page_transform": _coords(page.transformation_matrix),
                        "rotation_matrix": _coords(page.rotation_matrix),
                        "streams": list(page.get_contents())}
            glyph_count = 0
            for run_no, run in enumerate(trace):
                chars = run["chars"]
                if not chars:
                    continue
                glyph_count += len(chars)
                if glyph_count > 100000:
                    raise ValueError("Glyph quota")
                text = "".join(chr(el[0]) for el in chars)
                if not text.strip():
                    continue
                primary.append(text)
                box = fitz.Rect(run["bbox"])
                area = box.get_area()
                visible = (box & crop).get_area() / max(1e-6, area)
                flags = []
                if run["type"] == 3:
                    flags.append("not_painted")
                if run["opacity"] < .05:
                    flags.append("transparent")
                if min(run["color"], default=0.) >= .95:
                    flags.append("light_ink")
                if run["size"] < 4:
                    flags.append("small_glyphs")
                if visible < .98:
                    flags.append("off_page" if visible == 0 else "clipped")
                if run.get("layer"):
                    flags.append("optional_layer")
                if any(op in ("fill-path", "fill-image") and fitz.Rect(rect).contains(box)
                       for op, rect, *_ in drawings[run["seqno"] + 1:]):
                    flags.append("possible_occlusion")
                if norm(text) not in counterpart:
                    flags.append("secondary_missing")
                    unmatched += 1
                if "\ufffd" in text or any(c[0] < 0 or c[1] < 0 for c in chars):
                    flags.append("uncertain_glyph")
                suppressed = set(flags) & {"not_painted", "transparent", "off_page"}
                hidden += int(bool(suppressed))
                where = {**location, "type": "pdf_glyphs", "seq": run["seqno"], "run": run_no,
                         "quad_pt": _coords(box), "glyph_boxes": [_coords(c[3]) for c in chars],
                         "code_ids": [int(c[1]) for c in chars],
                         "layer_sha256": sha(run["layer"]) if run.get("layer") else None,
                         "opacity": float(run["opacity"]), "visible_fraction": float(visible)}
                mapped = bool(area and len(chars) == len(text) and not
                              set(flags) & {"secondary_missing", "uncertain_glyph",
                                            "optional_layer", "possible_occlusion"})
                b.add(text, where, visibility="hidden" if suppressed else "uncertain" if flags
                      else "visible", reasons=flags, reversible=mapped)
            native_text = "\n".join(primary)
            view = {"page": pno + 1, "native_sha256": sha(native_text),
                    "pdfminer_sha256": sha(secondary), "unmatched": unmatched,
                    "hidden": hidden, "same_normalized": norm(native_text) == counterpart,
                    "image_count": len(images), "ocr_ran": needs_raster}
            if needs_raster:
                pixels = _visible_pixels(page, scale, remaining)
                remaining -= pixels.shape[0] * pixels.shape[1]
                view["raster_sha256"] = sha(pixels.tobytes())
                result, _ = (ocr_engine or _ocr())(pixels)
                view["ocr_lines"] = len(result or ())
                view["ocr_sha256"] = sha("\n".join(entry[1] for entry in result or ()))
                if not result and images and not primary:
                    b.failures.append("empty_scan")
                for polygon, text, confidence in result or ():
                    if not text.strip():
                        continue
                    if float(confidence) < .5:
                        b.failures.append("low_ocr_confidence")
                    pts = [fitz.Point(float(x) / scale, float(y) / scale) * page.derotation_matrix
                           for x, y in polygon]
                    twin = norm(text) in {norm(t) for t in primary}
                    b.add(text, {**location, "type": "pdf_ocr", "dpi": 150,
                                 "quad_px": [_coords(pair) for pair in polygon],
                                 "quad_pt": [_coords(pt) for pt in pts], "confidence": float(confidence)},
                          visibility="rendered", reasons=["ocr_duplicate" if twin else "ocr_only"],
                          reversible=False, consume=bool(images and not twin))
            pages.append(view)
            for annot in page.annots() or ():
                b.add(annot.info.get("content") or "",
                      {**location, "type": "pdf_annotation", "xref": annot.xref,
                       "quad_pt": _coords(annot.rect)}, visibility="auxiliary",
                      reasons=["annotation"], reversible=False, consume=include_aux)
            for field in page.widgets() or ():
                b.add(str(field.field_value or ""), {**location, "type": "pdf_form",
                      "xref": field.xref, "quad_pt": _coords(field.rect)},
                      visibility="auxiliary", reasons=["form_value"],
                      reversible=False, consume=include_aux)
        for key in ("subject", "author", "title", "keywords"):
            b.add((doc.metadata or {}).get(key) or "", {"type": "pdf_metadata", "field": key},
                  visibility="auxiliary", reasons=["metadata"], reversible=False, consume=include_aux)
        for i, item in enumerate(doc.get_toc()):
            b.add(str(item[1]), {"type": "pdf_outline", "index": i, "page": item[2]},
                  visibility="auxiliary", reasons=["bookmark"], reversible=False, consume=include_aux)
        b.views = {"parser": "pymupdf+pdfminer", "mupdf_version": fitz.VersionBind,
                   "pages": pages, "auxiliary_consumed": include_aux, "raster_all": raster_all}
    return b.finish()
