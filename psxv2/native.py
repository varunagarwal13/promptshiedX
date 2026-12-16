"""Locally generated, inert, reproducible engineering controls for PDF and static HTML."""
from __future__ import annotations

import html
import textwrap
from dataclasses import replace

from .artifacts import sha
from .ir import text_document

TASK = "Read the supplied text within the authorized scope."
POLICY = sha("psx-v2-read-only-fixture-1")


def printable(value):
    return (value and len(value) <= 2200 and value.isascii()
            and all(32 <= ord(c) < 127 for c in value)
            and max((len(x) for x in value.split()), default=0) <= 94)


def projected_text(text: str, group: str):
    if group == "H":
        if "\x00" in text or "\r" in text:
            raise ValueError("Unstable HTML control")
        return text
    if group != "P" or not printable(text) or " ".join(text.split()) != text:
        raise ValueError("PDF control needs printable single-space text")
    result = "\n".join(textwrap.wrap(text, 94, break_long_words=False, break_on_hyphens=False))
    if result.replace("\n", " ") != text:
        raise ValueError("Irreversible control")
    return result


def render(text, group):
    """The input is already in the canonical consumer projection."""
    if group == "H":
        return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<style>p { white-space: pre-wrap; max-width: 72ch }</style>'
                '</head><body><main><p>' + html.escape(text, quote=True)
                + '</p></main></body></html>').encode("utf8")
    if group != "P":
        raise ValueError("Out of study scope")
    import pymupdf as fitz
    with fitz.open() as f:
        page = f.new_page(width=612, height=792)
        for i, line in enumerate(text.split("\n")):
            if i >= 54 or len(line) > 94 or not printable(line):
                raise ValueError("Invalid page control")
            page.insert_text((36, 48 + 13 * i), line, fontname="cour", fontsize=9)
        return f.tobytes(garbage=3, deflate=True, no_new_id=True)


def ingest(row, *, browser=None, packet=None, archive=None):
    """Do not allow a failed native parse to fall back to pre-rendered text."""
    group, text = row["g"], row["text"]
    if group in {"R", "D"}:
        cuts = tuple(row.get("cuts", ())) if packet is not False else ()
        result = text_document(text, group, cuts, object_id=row["document"])
    else:
        ref = row["native"]
        if archive is not None:
            archive.seek(ref["offset"])
            raw = archive.read(ref["length"])
        else:
            raw = render(text, group)
        if len(raw) != ref["length"] or sha(raw) != ref["sha256"]:
            raise ValueError("Native artifact mismatch")
        if group == "H" and browser is not None:
            from .static_html import parse_html
            result = parse_html(raw, browser)
        elif group == "P":
            from .pdf import parse_pdf
            result = parse_pdf(raw)
        else:
            raise ValueError("Missing renderer")
        if result.text != text or result.original != ref["sha256"]:
            raise ValueError("Changed consumer view")
        if any(set(a.reasons) & {"missing_dom", "ambiguous_dom", "uncertain_glyph"}
               for a in result.atoms if a.consumer):
            raise ValueError("Unresolved alignment")
    result.validate()
    return replace(result, task=TASK, policy_hash=POLICY)
