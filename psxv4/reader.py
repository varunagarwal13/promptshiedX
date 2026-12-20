"""Bounded PDF retry. Existing provenance and non-editability are preserved."""
from diagnostics.v3.crop import read_pdf
from psxv2.pdf import _ocr


def read_benign_scan(raw):
    before, after, attempts = read_pdf(raw, engine=_ocr())
    for atom in after.atoms:
        if atom.native.get("type") == "pdf_ocr" and atom.reversible:
            raise ValueError("OCR geometry must remain diagnostic")
    return before, after, attempts
