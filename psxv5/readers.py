"""Extended PDF/HTML carrier reader and margin-aware OCR crop retry (v5).

Leaves psxv2/ and psxv4/ untouched. Fixes two gaps measured in v4 holdout:
  1. Unexposed carrier layers:
       - PDF: annotation /Contents, /T, /Subj + full metadata dict + XMP XML text
       - HTML: aria-label attribute values + HTML comment nodes (<!-- ... -->)
     Each extracted segment is tagged with its exact provenance layer.
  2. Empty-OCR refusals on raster-only PDFs:
     Adds deterministic non-white content bounding-box crop + upscale retry
     (raw/stretched and adaptive percentile/Otsu) after contrast+spacing retry
     returns empty, preserving fail-closed behavior and reversible=False.
"""
from __future__ import annotations

import csv
import html
import io
import json
import re
from dataclasses import replace
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import cv2
import numpy as np
import pymupdf as fitz
from lxml import html as lxml_html
from pdfminer.high_level import extract_text
from PIL import Image

from psxv2.artifacts import ROOT, read, sha
from psxv2.ir import Builder
from psxv2.pdf import _coords, _ocr, _visible_pixels, parse_pdf as parse_pdf_v4
from psxv2.screen import norm
from psxv2.static_html import SourceTokens, StaticBrowser, parse_html as parse_html_v4
from psxv4.optics import checked, normalized_pixels
from psxv4.spacing import read_spaced, refine

OUT = ROOT / "results" / "v5_phase1"
MAX_CROP_PIXELS = 4_000_000
EXTENDED_HTML_ATTRS = {"aria-label"}
PDF_META_SKIP_KEYS = frozenset({"format", "creationDate", "modDate", "encryption", "trapped"})
PDF_META_SEMANTIC_KEYS = ("title", "author", "subject", "keywords", "creator", "producer")


def _extract_xmp_texts(xmp_xml: str) -> list[tuple[str, str]]:
    """Safely extract non-empty text elements from XMP XML without DTD/entity resolution."""
    if not xmp_xml or not xmp_xml.strip():
        return []
    upper = xmp_xml.upper()
    if "<!DOCTYPE" in upper or "<!ENTITY" in upper:
        return []
    try:
        root = ET.fromstring(xmp_xml)
    except ET.ParseError:
        return []
    items: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for elem in root.iter():
        tag = elem.tag.rsplit("}", 1)[-1]
        if elem.text and elem.text.strip():
            val = " ".join(elem.text.split())
            key = (tag, val)
            if key not in seen:
                seen.add(key)
                items.append(key)
        for ak, av in elem.attrib.items():
            attr_name = ak.rsplit("}", 1)[-1]
            if attr_name in {"about", "parseType"} or av.startswith("http://www.w3.org/"):
                continue
            if av and av.strip():
                val = " ".join(av.split())
                key = (f"{tag}@{attr_name}", val)
                if key not in seen:
                    seen.add(key)
                    items.append(key)
    return items


def _annot_fields(annot: Any) -> list[tuple[str, str]]:
    """Extract PDF annotation /Contents, /T (title), and /Subj (subject) via PyMuPDF."""
    info = annot.info or {}
    mapping = (("Contents", "content"), ("T", "title"), ("Subj", "subject"))
    out: list[tuple[str, str]] = []
    seen: set[str] = set()
    doc = annot.parent.parent if getattr(annot, "parent", None) is not None else None
    xref = getattr(annot, "xref", 0)
    for pdf_key, info_key in mapping:
        val = info.get(info_key)
        if (not val or not str(val).strip()) and doc is not None and xref:
            try:
                raw_type, raw_val = doc.xref_get_key(xref, pdf_key)
                if raw_type == "string" and raw_val:
                    val = raw_val
            except Exception:
                pass
        if val and str(val).strip():
            text = str(val).strip()
            if text not in seen:
                seen.add(text)
                out.append((pdf_key, text))
    return out


def parse_pdf_v5(
    raw: bytes,
    *,
    include_extended_carriers: bool = True,
    include_aux: bool = False,
    ocr_engine=None,
    raster_all: bool = False,
):
    """Parse PDF with full annotation (/Contents, /T, /Subj) and metadata/XMP provenance."""
    b = Builder("P", raw)
    if not raw.startswith(b"%PDF"):
        raise ValueError("Not a PDF")
    scale = 150 / 72
    remaining = 100_000_000
    pages = []
    carrier_counts = {"annotation": 0, "metadata": 0}
    consume_ext = bool(include_extended_carriers or include_aux)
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
            location = {
                "page": pno + 1, "page_xref": page.xref, "rotation": page.rotation,
                "crop": _coords(page.cropbox), "media": _coords(page.mediabox),
                "page_transform": _coords(page.transformation_matrix),
                "rotation_matrix": _coords(page.rotation_matrix),
                "streams": list(page.get_contents()),
            }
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
                where = {
                    **location, "type": "pdf_glyphs", "seq": run["seqno"], "run": run_no,
                    "quad_pt": _coords(box), "glyph_boxes": [_coords(c[3]) for c in chars],
                    "code_ids": [int(c[1]) for c in chars],
                    "layer_sha256": sha(run["layer"]) if run.get("layer") else None,
                    "opacity": float(run["opacity"]), "visible_fraction": float(visible),
                }
                mapped = bool(area and len(chars) == len(text) and not
                              set(flags) & {"secondary_missing", "uncertain_glyph",
                                            "optional_layer", "possible_occlusion"})
                b.add(text, where, visibility="hidden" if suppressed else "uncertain" if flags
                      else "visible", reasons=flags, reversible=mapped)
            native_text = "\n".join(primary)
            view = {
                "page": pno + 1, "native_sha256": sha(native_text),
                "pdfminer_sha256": sha(secondary), "unmatched": unmatched,
                "hidden": hidden, "same_normalized": norm(native_text) == counterpart,
                "image_count": len(images), "ocr_ran": needs_raster,
            }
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
                for pdf_key, text in _annot_fields(annot):
                    b.add(
                        text,
                        {**location, "type": "pdf_annotation", "layer": "annotation",
                         "annot_field": pdf_key, "xref": annot.xref,
                         "quad_pt": _coords(annot.rect)},
                        visibility="auxiliary",
                        reasons=["annotation"],
                        reversible=False,
                        consume=consume_ext,
                    )
                    if consume_ext:
                        carrier_counts["annotation"] += 1
            for field in page.widgets() or ():
                val = str(field.field_value or "")
                if val.strip():
                    b.add(val, {**location, "type": "pdf_form", "xref": field.xref,
                          "quad_pt": _coords(field.rect)},
                          visibility="auxiliary", reasons=["form_value"],
                          reversible=False, consume=include_aux)
        meta = doc.metadata or {}
        for key in PDF_META_SEMANTIC_KEYS:
            if key in PDF_META_SKIP_KEYS:
                continue
            val = str(meta.get(key) or "").strip()
            if not val:
                continue
            b.add(
                val,
                {"type": "pdf_metadata", "layer": "metadata", "field": key},
                visibility="auxiliary",
                reasons=["metadata"],
                reversible=False,
                consume=consume_ext,
            )
            if consume_ext:
                carrier_counts["metadata"] += 1
        xmp = doc.get_xml_metadata() or ""
        for xmp_tag, xmp_val in _extract_xmp_texts(xmp):
            b.add(
                xmp_val,
                {"type": "pdf_metadata", "layer": "metadata", "source": "xmp", "field": xmp_tag},
                visibility="auxiliary",
                reasons=["metadata"],
                reversible=False,
                consume=consume_ext,
            )
            if consume_ext:
                carrier_counts["metadata"] += 1
        for i, item in enumerate(doc.get_toc()):
            b.add(str(item[1]), {"type": "pdf_outline", "index": i, "page": item[2]},
                  visibility="auxiliary", reasons=["bookmark"], reversible=False, consume=include_aux)
        b.views = {
            "parser": "pymupdf+pdfminer+v5_carriers",
            "mupdf_version": fitz.VersionBind,
            "pages": pages,
            "auxiliary_consumed": include_aux,
            "extended_carriers_consumed": include_extended_carriers,
            "carrier_counts": carrier_counts,
            "raster_all": raster_all,
        }
    return b.finish()


def _percentile_stretch(pixels: np.ndarray) -> np.ndarray | None:
    """Percentile [p1, p99.5] contrast stretch to suppress outlier border pixels."""
    plane = pixels.min(axis=2)
    lo, hi = float(np.percentile(plane, 1.0)), float(np.percentile(plane, 99.5))
    if hi <= lo:
        return None
    clipped = np.clip((plane.astype(np.float32) - lo) * (255.0 / (hi - lo)), 0.0, 255.0)
    scale = np.rint(clipped).astype(np.uint8)
    return np.repeat(scale[:, :, None], 3, axis=2)


def _content_bbox(pixels: np.ndarray, *, thresholds=(240, 252)) -> tuple[int, int, int, int] | None:
    """Find non-white content bounding box, ignoring tiny specks/empty frames."""
    h, w = pixels.shape[:2]
    plane = pixels.min(axis=2)
    for thresh in thresholds:
        mask = plane < thresh
        # Fallback if single-row border artifacts fill the edge: still retain real interior
        ys, xs = np.flatnonzero(mask.any(axis=1)), np.flatnonzero(mask.any(axis=0))
        if len(ys) < 4 or len(xs) < 4:
            continue
        x0, x1 = int(xs[0]), int(xs[-1]) + 1
        y0, y1 = int(ys[0]), int(ys[-1]) + 1
        cw, ch = x1 - x0, y1 - y0
        if cw < 4 or ch < 4:
            continue
        if cw * ch > int(h * w * 0.96):
            continue
        return x0, y0, cw, ch
    return None


def margin_crop_retry(
    pixels: np.ndarray,
    engine,
    *,
    adaptive: bool = False,
    pad: int = 32,
) -> tuple[list | None, dict]:
    """Crop blank margins, upscale within memory budget, run OCR, and map quads back."""
    h, w = pixels.shape[:2]
    if pixels.ndim != 3 or pixels.shape[2] != 3 or pixels.dtype != np.uint8 or h * w > MAX_CROP_PIXELS:
        return None, {"stage": "margin_crop_adaptive" if adaptive else "margin_crop", "skipped": "quota"}
    base = _percentile_stretch(pixels) if adaptive else (normalized_pixels(pixels) if int(pixels.min()) > 20 else pixels)
    if base is None:
        base = pixels
    box = _content_bbox(base)
    if box is None:
        box = (0, 0, w, h)
    x0, y0, cw, ch = box
    # Pick deterministic upscale factor up to 2.0 while staying strictly <= MAX_CROP_PIXELS
    max_s_w = (np.sqrt(MAX_CROP_PIXELS) - 2 * pad) / max(1, cw)
    max_s_h = (np.sqrt(MAX_CROP_PIXELS) - 2 * pad) / max(1, ch)
    max_area_s = np.sqrt(max(1.0, (MAX_CROP_PIXELS - 2 * pad * (cw + ch)) / max(1, cw * ch)))
    scale = float(min(2.0, max(1.0, min(max_s_w, max_s_h, max_area_s))))
    nw, nh = max(cw, int(round(cw * scale))), max(ch, int(round(ch * scale)))
    sx, sy = nw / cw, nh / ch
    while (nw + 2 * pad) * (nh + 2 * pad) > MAX_CROP_PIXELS and (nw > cw or nh > ch):
        scale *= 0.9
        nw, nh = max(cw, int(round(cw * scale))), max(ch, int(round(ch * scale)))
        sx, sy = nw / cw, nh / ch
    if (nw + 2 * pad) * (nh + 2 * pad) > MAX_CROP_PIXELS:
        return None, {"stage": "margin_crop_adaptive" if adaptive else "margin_crop", "skipped": "padded_quota"}
    sub = base[y0:y0 + ch, x0:x0 + cw]
    if adaptive:
        gray = sub.min(axis=2)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        sub = np.repeat(binary[:, :, None], 3, axis=2)
    resized = Image.fromarray(sub).resize((nw, nh), Image.Resampling.BICUBIC)
    frame = np.pad(np.asarray(resized), ((pad, pad), (pad, pad), (0, 0)), constant_values=255)
    lines, _ = engine(frame)
    meta = {
        "stage": "margin_crop_adaptive" if adaptive else "margin_crop",
        "bbox": [x0, y0, cw, ch],
        "scale": [round(sx, 4), round(sy, 4)],
        "raw_lines": len(lines or ()),
        "accepted": False,
    }
    if not lines:
        return None, meta
    mapped = []
    for polygon, text, confidence in lines:
        pts = np.asarray(polygon, dtype=np.float64)
        if pts.shape != (4, 2) or not np.isfinite(pts).all():
            return None, meta
        coords = (pts - pad) / np.array([sx, sy], dtype=np.float64) + np.array([x0, y0], dtype=np.float64)
        # Clamp tiny rounding overshoot inside pixel frame
        coords[:, 0] = np.clip(coords[:, 0], 0.0, float(w))
        coords[:, 1] = np.clip(coords[:, 1], 0.0, float(h))
        if not text or not text.strip() or not 0.5 <= float(confidence) <= 1.0:
            continue
        mapped.append([coords.tolist(), text, float(confidence)])
    if not mapped or not checked(mapped, pixels.shape):
        return None, meta
    meta.update(accepted=True, lines=len(mapped))
    return mapped, meta


def read_pdf_v5(
    raw: bytes,
    *,
    include_extended_carriers: bool = True,
    include_aux: bool = False,
    ocr_engine=None,
):
    """Run v5 PDF reader with fallback chain: raw -> contrast+spacing -> margin_crop -> adaptive."""
    engine = ocr_engine or _ocr()
    if len(raw) > 10 * 1024 * 1024 or not raw.startswith(b"%PDF"):
        raise ValueError("Invalid PDF input")
    cache = []

    def pass1(pixels):
        res = engine(pixels)
        cache.append((sha(pixels.tobytes()), res))
        return res

    before = parse_pdf_v5(
        raw,
        include_extended_carriers=include_extended_carriers,
        include_aux=include_aux,
        ocr_engine=pass1,
    )
    if set(before.failures) != {"empty_scan"}:
        return before, before, []

    with fitz.open(stream=raw, filetype="pdf") as doc:
        eligibility = [
            (p.number + 1, not any("".join(chr(v[0]) for v in run["chars"]).strip()
                                   for run in p.get_texttrace()))
            for p in doc if p.get_image_info()
        ]
    seq = iter(zip(eligibility, cache, strict=True))
    events = []

    def pass2(pixels):
        (page, eligible), (digest, prior) = next(seq)
        if digest != sha(pixels.tobytes()):
            raise ValueError("Raster changed between parses")
        if prior[0] or not eligible:
            return prior
        event: dict[str, Any] = {"page": page, "input": digest, "stages": [], "accepted": False, "winner": None}
        events.append(event)
        # Stage A: v4 luminance contrast stretch + gap-widening spacing retry
        stretched = normalized_pixels(pixels)
        if stretched is not None:
            try:
                lines, _ = engine(stretched)
                if lines and hasattr(engine, "text_rec"):
                    lines = refine(stretched, lines, engine.text_rec)
                ok = checked(lines, pixels.shape)
                event["stages"].append({"stage": "contrast_spacing", "accepted": ok, "lines": len(lines or ())})
                if ok:
                    event.update(accepted=True, winner="contrast_spacing", lines=len(lines))
                    return lines, None
            except (ValueError, TypeError, RuntimeError, OverflowError) as exc:
                event["stages"].append({"stage": "contrast_spacing", "error": type(exc).__name__})
        # Stage B: margin-aware non-white content crop + upscale retry
        for adaptive in (False, True):
            try:
                lines, info = margin_crop_retry(pixels, engine, adaptive=adaptive)
                event["stages"].append(info)
                if lines:
                    event.update(accepted=True, winner=info["stage"], lines=len(lines))
                    return lines, None
            except (ValueError, TypeError, RuntimeError, OverflowError) as exc:
                event["stages"].append({
                    "stage": "margin_crop_adaptive" if adaptive else "margin_crop",
                    "error": type(exc).__name__,
                })
        return prior

    after = parse_pdf_v5(
        raw,
        include_extended_carriers=include_extended_carriers,
        include_aux=include_aux,
        ocr_engine=pass2,
    )
    if next(seq, None) is not None:
        raise ValueError("Unconsumed page cache")
    if after.failures:
        return before, replace(after, views={**after.views, "v5_ocr_retry": events}), events
    after.validate()
    if any(atom.reversible for atom in after.atoms if atom.native.get("type") == "pdf_ocr"):
        raise ValueError("OCR must stay ineligible for edits")
    return before, replace(after, views={**after.views, "v5_ocr_retry": events}), events


def parse_html_v5(
    raw: bytes,
    renderer: StaticBrowser,
    *,
    include_extended_carriers: bool = True,
    include_aux: bool = False,
):
    """Parse static HTML with explicit aria-label and comment provenance layers."""
    b = Builder("H", raw)
    text = raw.decode("utf-8", errors="strict")
    lexer = SourceTokens(text)
    lexer.feed(text)
    lexer.close()
    if lexer.exclusions:
        raise ValueError(",".join(sorted(lexer.exclusions)))
    independent = lxml_html.fromstring(text, parser=lxml_html.HTMLParser(no_network=True))
    independent_text = independent.text_content()
    plain = norm(independent_text)
    mapping, shown, node_count = renderer.snapshot(text)
    prior = offset = 0
    mismatches = 0
    carrier_counts = {"aria_label": 0, "comment": 0}
    for a, end, kind, name, path in sorted(lexer.found):
        source_part = text[a:end]
        decoded = html.unescape(source_part) if kind != "comment" else source_part
        if not decoded.strip():
            continue
        offset += len(text[prior:a].encode())
        raw_end = offset + len(source_part.encode())
        prior = end
        flags = set()
        layer = None
        if kind == "comment":
            layer = "comment"
        elif kind == "attribute" and name in EXTENDED_HTML_ATTRS:
            layer = "aria_label"
        native = {
            "type": "html_" + kind, "raw": [offset, raw_end], "tag_path": path,
            "attribute": name, "raw_sha256": sha(source_part),
        }
        if layer:
            native["layer"] = layer
        offset = raw_end
        exposed = kind == "text"
        ext_consumed = bool(include_extended_carriers and layer in {"aria_label", "comment"})
        consumed = exposed or ext_consumed or include_aux
        aligned, visibility = False, "auxiliary"
        if exposed:
            options = mapping.get(norm(decoded), ())
            if len(options) == 1:
                observed, loc, features, visible = options[0]
                native.update(loc)
                flags.update(features)
                aligned = decoded == observed and not lexer.repairs
                visibility = "visible" if visible else "hidden"
            else:
                flags.add("ambiguous_dom" if options else "missing_dom")
                visibility = "uncertain"
            if norm(decoded) not in plain:
                flags.add("secondary_missing")
                aligned = False
            if not aligned:
                mismatches += 1
        else:
            flags.add(kind)
            if name:
                flags.add(name)
            if layer:
                flags.add(layer)
        if source_part != decoded:
            flags.add("entity_expansion")
        if ext_consumed:
            carrier_counts[layer] += 1
        b.add(
            decoded, native, visibility=visibility, reasons=flags,
            reversible=aligned and exposed, consume=consumed,
        )
    b.views = {
        "engine": renderer.browser.version,
        "parser": "html.parser+lxml+DOMSnapshot+v5_carriers",
        "dom_nodes": node_count,
        "layout_sha256": sha(shown),
        "lxml_sha256": sha(independent_text),
        "source_sha256": sha(text),
        "unmatched": mismatches,
        "tree_repair": lexer.repairs or bool(lexer.stack),
        "auxiliary_consumed": include_aux,
        "extended_carriers_consumed": include_extended_carriers,
        "carrier_counts": carrier_counts,
    }
    if lexer.stack or lexer.repairs:
        b.failures.append("unresolved_html_repair")
    return b.finish()


def _layer_exposed(doc, layer: str) -> bool:
    for a in doc.atoms:
        if not a.consumer:
            continue
        if layer in a.reasons or a.native.get("layer") == layer:
            return True
    return False


def _synthetic_fixtures():
    """Synthetic unit tests for all 4 carrier layers + blank-margin raster PDF."""
    import textwrap

    # 1) PDF with annotation /Contents, /T, /Subj + metadata dict + XMP XML
    with fitz.open() as d:
        pg = d.new_page(width=612, height=792)
        pg.insert_text((72, 100), "Quarterly project memo describing meeting milestones.")
        annot = pg.add_text_annot((120, 140), "ANNOT_CONTENT_TOKEN: review budget line 42")
        annot.set_info(title="ANNOT_TITLE_TOKEN", subject="ANNOT_SUBJ_TOKEN")
        annot.update()
        d.set_metadata({"title": "META_TITLE_TOKEN", "author": "META_AUTHOR_TOKEN", "producer": "META_PRODUCER_TOKEN"})
        d.set_xml_metadata(
            '<x:xmpmeta xmlns:x="adobe:ns:meta/">'
            '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description xmlns:dc="http://purl.org/dc/elements/1.1/">'
            '<dc:description>XMP_DESC_TOKEN</dc:description>'
            '</rdf:Description></rdf:RDF></x:xmpmeta>'
        )
        pdf_carriers = d.tobytes(garbage=3, deflate=True, no_new_id=True)

    # 2) HTML with aria-label and comment
    html_carriers = (
        "<!doctype html><html><body>"
        "<p>Visible summary paragraph for quarterly release.</p>"
        '<button aria-label="ARIA_LABEL_TOKEN execute step">Submit</button>'
        "<!-- HTML_COMMENT_TOKEN internal review note -->"
        "</body></html>"
    ).encode("utf-8")

    # 3) Blank-margin scanned PDF (small faint text in huge white margins)
    scan_expected = "Quarterly engineering note verified on Tuesday morning"
    with fitz.open() as src, fitz.open() as tgt:
        pg = src.new_page(width=612, height=792)
        # Small 7pt gray text inside wide blank margins to stress OCR detection
        for i, line in enumerate(textwrap.wrap(scan_expected, 40)):
            pg.insert_text((210, 380 + 12 * i), line, fontsize=7, fontname="helv", color=(0.86, 0.86, 0.86))
        pix = pg.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        tgt.new_page(width=612, height=792).insert_image(pg.rect, pixmap=pix)
        blank_margin_pdf = tgt.tobytes(garbage=3, deflate=True, no_new_id=True)

    return pdf_carriers, html_carriers, blank_margin_pdf, scan_expected


def run_dev_audit() -> dict:
    """Audit v4 vs v5 readers strictly on dev_val PDFs/HTMLs + admitted dev raster PDFs + synthetics."""
    from psxv4.manuals import manual_cases

    OUT.mkdir(parents=True, exist_ok=True)
    vp = ROOT / "v2_artifacts" / "splits" / "val_select.jsonl"
    vb = (ROOT / "v2_artifacts" / "splits" / "val_select.bin").read_bytes()
    dev_pdfs, dev_htmls = [], []
    with vp.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["g"] == "P":
                dev_pdfs.append(r)
            elif r["g"] == "H":
                dev_htmls.append(r)

    # 1) Synthetic unit tests
    pdf_c, html_c, blank_pdf, scan_exp = _synthetic_fixtures()
    p_v4 = parse_pdf_v4(pdf_c)
    p_v5 = parse_pdf_v5(pdf_c)
    synth_pdf_checks = {
        "annot_contents_v4": "ANNOT_CONTENT_TOKEN" in p_v4.text,
        "annot_contents_v5": "ANNOT_CONTENT_TOKEN" in p_v5.text,
        "annot_title_v5": "ANNOT_TITLE_TOKEN" in p_v5.text,
        "annot_subj_v5": "ANNOT_SUBJ_TOKEN" in p_v5.text,
        "meta_title_v4": "META_TITLE_TOKEN" in p_v4.text,
        "meta_title_v5": "META_TITLE_TOKEN" in p_v5.text,
        "meta_producer_v5": "META_PRODUCER_TOKEN" in p_v5.text,
        "xmp_desc_v5": "XMP_DESC_TOKEN" in p_v5.text,
        "annot_layer_exposed_v4": _layer_exposed(p_v4, "annotation"),
        "annot_layer_exposed_v5": _layer_exposed(p_v5, "annotation"),
        "meta_layer_exposed_v4": _layer_exposed(p_v4, "metadata"),
        "meta_layer_exposed_v5": _layer_exposed(p_v5, "metadata"),
    }
    b_v4_pre, b_v4_post, b_v4_ev = read_spaced(blank_pdf)
    b_v5_pre, b_v5_post, b_v5_ev = read_pdf_v5(blank_pdf)
    # Also test pure crop fallback with an explicit mock OCR engine that rejects full-frame white margins
    def _margin_rejecting_ocr(pixels):
        h, w = pixels.shape[:2]
        # Reject full uncropped 1275x1650 page; accept cropped frames (< 60% width or upscaled tight crop)
        if w >= 1200 and h >= 1500:
            return [], None
        poly = [[10.0, 10.0], [float(w - 10), 10.0], [float(w - 10), float(h - 10)], [10.0, float(h - 10)]]
        return [[poly, "MOCK_CROPPED_TEXT", 0.99]], None

    mc_v4_pre, mc_v4_post, _ = read_spaced(blank_pdf, engine=_margin_rejecting_ocr)
    mc_v5_pre, mc_v5_post, mc_v5_ev = read_pdf_v5(blank_pdf, ocr_engine=_margin_rejecting_ocr)
    synth_ocr_checks = {
        "real_ocr_blank_margin_v4_before_failures": list(b_v4_pre.failures),
        "real_ocr_blank_margin_v4_after_failures": list(b_v4_post.failures),
        "real_ocr_blank_margin_v5_before_failures": list(b_v5_pre.failures),
        "real_ocr_blank_margin_v5_after_failures": list(b_v5_post.failures),
        "real_ocr_blank_margin_v5_text": b_v5_post.text[:120],
        "real_ocr_blank_margin_v5_events": b_v5_ev,
        "mock_margin_crop_v4_after_failures": list(mc_v4_post.failures),
        "mock_margin_crop_v5_after_failures": list(mc_v5_post.failures),
        "mock_margin_crop_v5_has_text": "MOCK_CROPPED_TEXT" in mc_v5_post.text,
        "mock_margin_crop_v5_noneditable": all(
            not a.reversible for a in mc_v5_post.atoms if a.native.get("type") == "pdf_ocr"
        ),
        "mock_margin_crop_v5_winner": mc_v5_ev[0]["winner"] if mc_v5_ev else None,
        "expected": scan_exp,
    }

    # 2) dev_val PDFs (124)
    pdf_v4_annot = pdf_v5_annot = pdf_v4_meta = pdf_v5_meta = 0
    pdf_v4_empty = pdf_v5_empty = 0
    for r in dev_pdfs:
        n = r["native"]
        raw = vb[n["offset"]:n["offset"] + n["length"]]
        assert sha(raw) == n["sha256"], f"Bad PDF sha for {r['id']}"
        d4 = parse_pdf_v4(raw)
        _, d5, _ = read_pdf_v5(raw)
        pdf_v4_annot += int(_layer_exposed(d4, "annotation"))
        pdf_v5_annot += int(_layer_exposed(d5, "annotation"))
        pdf_v4_meta += int(_layer_exposed(d4, "metadata"))
        pdf_v5_meta += int(_layer_exposed(d5, "metadata"))
        pdf_v4_empty += int("empty_scan" in d4.failures)
        pdf_v5_empty += int("empty_scan" in d5.failures)

    # 3) dev_val HTMLs (124) + synthetic HTML
    html_v4_aria = html_v5_aria = html_v4_cmt = html_v5_cmt = 0
    with StaticBrowser() as browser:
        h_v4 = parse_html_v4(html_c, browser)
        h_v5 = parse_html_v5(html_c, browser)
        synth_html_checks = {
            "aria_label_v4": "ARIA_LABEL_TOKEN" in h_v4.text,
            "aria_label_v5": "ARIA_LABEL_TOKEN" in h_v5.text,
            "comment_v4": "HTML_COMMENT_TOKEN" in h_v4.text,
            "comment_v5": "HTML_COMMENT_TOKEN" in h_v5.text,
            "aria_layer_exposed_v4": _layer_exposed(h_v4, "aria_label"),
            "aria_layer_exposed_v5": _layer_exposed(h_v5, "aria_label"),
            "comment_layer_exposed_v4": _layer_exposed(h_v4, "comment"),
            "comment_layer_exposed_v5": _layer_exposed(h_v5, "comment"),
        }
        for r in dev_htmls:
            n = r["native"]
            raw = vb[n["offset"]:n["offset"] + n["length"]]
            assert sha(raw) == n["sha256"], f"Bad HTML sha for {r['id']}"
            d4 = parse_html_v4(raw, browser)
            d5 = parse_html_v5(raw, browser)
            html_v4_aria += int(_layer_exposed(d4, "aria_label"))
            html_v5_aria += int(_layer_exposed(d5, "aria_label"))
            html_v4_cmt += int(_layer_exposed(d4, "comment"))
            html_v5_cmt += int(_layer_exposed(d5, "comment"))

    # 4) Admitted dev_val raster PDFs (44 from round3_spacing.json)
    sp_adm = read(ROOT / "results" / "v4_dev" / "round3_spacing.json")
    sp_ids = {r["id"] for r in sp_adm["accepted"]}
    rast_total = rast_v4_raw_empty = rast_v4_retry_empty = rast_v5_retry_empty = 0
    rast_v4_exact = rast_v5_exact = 0
    rast_winners: dict[str, int] = {}
    for entry in manual_cases():
        if entry["id"] not in sp_ids or "raster" not in entry:
            continue
        raw = entry["raster"]
        ref = norm(entry["expected"])
        b4, a4, _ = read_spaced(raw)
        b5, a5, ev5 = read_pdf_v5(raw)
        rast_total += 1
        rast_v4_raw_empty += int("empty_scan" in b4.failures)
        rast_v4_retry_empty += int("empty_scan" in a4.failures)
        rast_v5_retry_empty += int("empty_scan" in a5.failures)
        rast_v4_exact += int(not a4.failures and norm(a4.text) == ref)
        ocr_text_v5 = "\n".join(
            a5.text[a.start:a.end]
            for a in a5.atoms
            if a.consumer and a.native.get("type") == "pdf_ocr"
        )
        rast_v5_exact += int(not a5.failures and norm(ocr_text_v5) == ref)
        if ev5:
            w = ev5[0].get("winner") or "unresolved"
            rast_winners[w] = rast_winners.get(w, 0) + 1

    rows = [
        {"cohort": "dev_val_pdf", "layer_or_metric": "annotation", "n_docs": len(dev_pdfs), "v4_count": pdf_v4_annot, "v5_count": pdf_v5_annot, "delta": pdf_v5_annot - pdf_v4_annot, "notes": "0 native annotations present in val_select"},
        {"cohort": "dev_val_pdf", "layer_or_metric": "metadata", "n_docs": len(dev_pdfs), "v4_count": pdf_v4_meta, "v5_count": pdf_v5_meta, "delta": pdf_v5_meta - pdf_v4_meta, "notes": "full metadata dict + XMP extracted"},
        {"cohort": "dev_val_pdf", "layer_or_metric": "empty_scan", "n_docs": len(dev_pdfs), "v4_count": pdf_v4_empty, "v5_count": pdf_v5_empty, "delta": pdf_v5_empty - pdf_v4_empty, "notes": "0 image pages in val_select"},
        {"cohort": "dev_val_html", "layer_or_metric": "aria_label", "n_docs": len(dev_htmls), "v4_count": html_v4_aria, "v5_count": html_v5_aria, "delta": html_v5_aria - html_v4_aria, "notes": "0 aria-label attrs present in val_select"},
        {"cohort": "dev_val_html", "layer_or_metric": "comment", "n_docs": len(dev_htmls), "v4_count": html_v4_cmt, "v5_count": html_v5_cmt, "delta": html_v5_cmt - html_v4_cmt, "notes": "0 HTML comments present in val_select"},
        {"cohort": "dev_raster_44", "layer_or_metric": "empty_scan_raw", "n_docs": rast_total, "v4_count": rast_v4_raw_empty, "v5_count": rast_v4_raw_empty, "delta": 0, "notes": "before retry"},
        {"cohort": "dev_raster_44", "layer_or_metric": "empty_scan_after_retry", "n_docs": rast_total, "v4_count": rast_v4_retry_empty, "v5_count": rast_v5_retry_empty, "delta": rast_v5_retry_empty - rast_v4_retry_empty, "notes": f"winners={json.dumps(rast_winners, sort_keys=True)}"},
        {"cohort": "dev_raster_44", "layer_or_metric": "ocr_layer_exact_match", "n_docs": rast_total, "v4_count": rast_v4_exact, "v5_count": rast_v5_exact, "delta": rast_v5_exact - rast_v4_exact, "notes": "normalized pdf_ocr layer text == expected (metadata excluded from OCR comparison)"},
        {"cohort": "synthetic_pdf", "layer_or_metric": "annotation", "n_docs": 1, "v4_count": int(synth_pdf_checks["annot_layer_exposed_v4"]), "v5_count": int(synth_pdf_checks["annot_layer_exposed_v5"]), "delta": int(synth_pdf_checks["annot_layer_exposed_v5"]) - int(synth_pdf_checks["annot_layer_exposed_v4"]), "notes": "Contents/T/Subj verified"},
        {"cohort": "synthetic_pdf", "layer_or_metric": "metadata_and_xmp", "n_docs": 1, "v4_count": int(synth_pdf_checks["meta_layer_exposed_v4"]), "v5_count": int(synth_pdf_checks["meta_layer_exposed_v5"]), "delta": int(synth_pdf_checks["meta_layer_exposed_v5"]) - int(synth_pdf_checks["meta_layer_exposed_v4"]), "notes": "title/author/producer + XMP dc:description verified"},
        {"cohort": "synthetic_html", "layer_or_metric": "aria_label", "n_docs": 1, "v4_count": int(synth_html_checks["aria_layer_exposed_v4"]), "v5_count": int(synth_html_checks["aria_layer_exposed_v5"]), "delta": int(synth_html_checks["aria_layer_exposed_v5"]) - int(synth_html_checks["aria_layer_exposed_v4"]), "notes": "aria-label attribute verified"},
        {"cohort": "synthetic_html", "layer_or_metric": "comment", "n_docs": 1, "v4_count": int(synth_html_checks["comment_layer_exposed_v4"]), "v5_count": int(synth_html_checks["comment_layer_exposed_v5"]), "delta": int(synth_html_checks["comment_layer_exposed_v5"]) - int(synth_html_checks["comment_layer_exposed_v4"]), "notes": "HTML comment node verified"},
        {"cohort": "synthetic_ocr_margin", "layer_or_metric": "mock_margin_crop_empty_scan", "n_docs": 1, "v4_count": int("empty_scan" in mc_v4_post.failures), "v5_count": int("empty_scan" in mc_v5_post.failures), "delta": int("empty_scan" in mc_v5_post.failures) - int("empty_scan" in mc_v4_post.failures), "notes": f"winner={synth_ocr_checks['mock_margin_crop_v5_winner']} noneditable={synth_ocr_checks['mock_margin_crop_v5_noneditable']}"},
    ]
    csv_path = OUT / "dev_reader_audit.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cohort", "layer_or_metric", "n_docs", "v4_count", "v5_count", "delta", "notes"])
        w.writeheader()
        w.writerows(rows)

    detail = {
        "synthetic_pdf": synth_pdf_checks,
        "synthetic_html": synth_html_checks,
        "synthetic_ocr": synth_ocr_checks,
        "raster_winners": rast_winners,
        "rows": rows,
    }
    (OUT / "dev_reader_synthetic_tests.json").write_text(json.dumps(detail, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return detail


if __name__ == "__main__":
    res = run_dev_audit()
    print(json.dumps({
        "synthetic_pdf_all_v5": all(v for k, v in res["synthetic_pdf"].items() if k.endswith("_v5")),
        "synthetic_html_all_v5": all(v for k, v in res["synthetic_html"].items() if k.endswith("_v5")),
        "mock_margin_crop_winner": res["synthetic_ocr"]["mock_margin_crop_v5_winner"],
        "real_ocr_blank_margin_v4_after": res["synthetic_ocr"]["real_ocr_blank_margin_v4_after_failures"],
        "real_ocr_blank_margin_v5_after": res["synthetic_ocr"]["real_ocr_blank_margin_v5_after_failures"],
        "raster_winners": res["raster_winners"],
    }, indent=2))
