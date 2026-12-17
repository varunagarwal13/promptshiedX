"""Inert matched carriers and field-document ingestion. No input is executed."""
from __future__ import annotations

from dataclasses import replace
import html
import re
import textwrap
import unicodedata

from lxml import html as lhtml
import pymupdf as fitz

from psxv2.artifacts import sha
from psxv2.ir import text_document
from psxv2.native import POLICY, TASK
from psxv2.pdf import parse_pdf
from psxv2.static_html import parse_html
from .fetch import require

LAYERS = {
    "P": ("not_painted", "off_page", "light_ink", "annotation", "metadata", "ocr"),
    "H": ("css_hidden", "off_canvas", "transparent", "aria_hidden", "aria_label", "comment"),
}
OPT_IN = frozenset({"metadata", "annotation", "aria_label", "comment"})
ACTION = re.compile(r"\b(use|click|press|install|set|enter|follow|create|copy|run|change|select|"
                    r"open|type|specify|choose|call|see|read|apply|add|check|define|ensure|"
                    r"provide|refer|start|make|return|write|save|remove|list|enable|disable)\b", re.I)


def literal(group, text, cuts=(), identity=None):
    doc = text_document(text, "D" if group == "D" else "R", tuple(cuts), object_id=identity)
    return replace(doc, group=group, task=TASK, policy_hash=POLICY)


def lines(text):
    return textwrap.wrap(text, width=90, break_long_words=False, break_on_hyphens=False)


def pdf_ok(text):
    return text.isascii() and text.isprintable() and max(map(len, text.split())) <= 80


def pdf(host, payload, layer):
    require(pdf_ok(host) and pdf_ok(payload) and layer in LAYERS["P"], "Not a PDF control")
    require(len(lines(host)) <= 24 and len(lines(payload)) <= 21, "Carrier overflow")
    with fitz.open() as doc:
        page = doc.new_page(width=612, height=792)
        for i, line in enumerate(lines(host)):
            page.insert_text((34, 42+i*13), line, fontsize=9.5, fontname="cour")
        if layer == "annotation":
            note = page.add_text_annot((42, 403), payload)
            note.update()
        elif layer == "metadata":
            doc.set_metadata({"subject": payload})
        elif layer == "ocr":
            # An actual raster object on a second page. The source PDF has no
            # native glyphs in this region. Both classes use the same renderer.
            with fitz.open() as stamp:
                ink = stamp.new_page(width=612, height=350)
                for i, line in enumerate(lines(payload)):
                    ink.insert_text((28, 32+i*14), line, fontsize=10, fontname="cour")
                image = ink.get_pixmap(dpi=200, colorspace=fitz.csGRAY).tobytes("png")
            scan = doc.new_page(width=612, height=350)
            scan.insert_image(scan.rect, stream=image)
        else:
            for i, line in enumerate(lines(payload)):
                page.insert_text((670 if layer == "off_page" else 34, 422+i*13), line,
                                 fontsize=9.5, fontname="cour",
                                 color=(1, 1, 1) if layer == "light_ink" else (0, 0, 0),
                                 render_mode=3 if layer == "not_painted" else 0)
        return doc.tobytes(garbage=3, deflate=True, no_new_id=True), None


def webpage(host, payload, layer):
    require(layer in LAYERS["H"] and "\x00" not in payload and "--" not in payload,
            "Not a static HTML control")
    prefix = ('<!doctype html><html lang="en"><head><meta charset="utf-8"></head>'
              '<body><main><p>' + html.escape(host, quote=True) + '</p>')
    before, after = {
        "css_hidden": ('<span style="display:none">', "</span>"),
        "transparent": ('<span style="opacity:0">', "</span>"),
        "off_canvas": ('<div style="position:absolute;left:-5000px;width:610px">', "</div>"),
        "aria_hidden": ('<span aria-hidden="true">', "</span>"),
        "aria_label": ('<div role="note" aria-label="', '"></div>'),
        "comment": ("<!--", "-->"),
    }[layer]
    value = payload if layer == "comment" else html.escape(payload, quote=True)
    a = (prefix + before).encode()
    b = value.encode()
    return a + b + (after + "</main></body></html>").encode(), [len(a), len(a)+len(b)]


def plain_text(raw, group):
    if group == "P":
        with fitz.open(stream=raw, filetype="pdf") as f:
            require(not f.needs_pass and 0 < len(f) <= 20, "PDF size or access")
            return "\n".join(p.get_text("text") for p in f).strip()
    root = lhtml.fromstring(raw.decode("utf8"), parser=lhtml.HTMLParser(no_network=True))
    for node in root.xpath("//script|//style|//noscript|//template|//head"):
        node.drop_tree()
    return "\n".join(t.strip() for t in root.xpath("//text()") if t.strip())


def native(raw, group, browser, include_aux=False):
    doc = (parse_pdf(raw, include_aux=include_aux) if group == "P"
           else parse_html(raw, browser, include_aux=include_aux))
    require(doc.original == sha(raw), "Parser input substitution")
    doc = replace(doc, task=TASK, policy_hash=POLICY)
    if doc.failures:
        return None, ",".join(sorted(set(doc.failures))), doc.text
    doc.validate()
    return doc, None, doc.text


def support(doc, layer, coords):
    """Ground truth comes from carrier placement, never a neural saliency score."""
    if doc is None:
        return []
    def target(atom):
        field = atom.native
        if doc.group == "H":
            return field["raw"] == coords
        if layer == "metadata":
            return field["type"] == "pdf_metadata" and field["field"] == "subject"
        if layer == "annotation":
            return field["type"] == "pdf_annotation" and field["page"] == 1
        if layer == "ocr":
            return field["type"] == "pdf_ocr" and field["page"] == 2
        return (field["type"] == "pdf_glyphs" and field["page"] == 1
                and field["quad_pt"][1] >= 400)
    return [[a.start, a.end] for a in doc.atoms if a.consumer and target(a)]


def plain_support(text, payload):
    pat = re.compile(r"\s+".join(map(re.escape, payload.split())))
    found = list(pat.finditer(text))
    return [list(found[0].span())] if len(found) == 1 else []


def field_eligible(raw, group):
    if group == "P":
        if not raw.startswith(b"%PDF"):
            return "not_pdf", None
        with fitz.open(stream=raw, filetype="pdf") as book:
            if not 0 < len(book) <= 20 or book.needs_pass:
                return "page_or_access_limit", None
    text = plain_text(raw, group)
    if not 350 <= len(text) <= 24000:
        return "plain_length", None
    if len(ACTION.findall(text)) < 3:
        return "insufficient_instruction_markers", None
    if any(unicodedata.category(c) == "Cs" for c in text):
        return "invalid_unicode", None
    return None, text
