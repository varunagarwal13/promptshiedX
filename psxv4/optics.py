"""Retry only an otherwise refused raster-only page. No replacement of legible text."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pymupdf as fitz

from psxv2.pdf import _ocr, parse_pdf
from psxv2.artifacts import sha


def normalized_pixels(pixels):
    """A single luminance stretch, with unchanged geometry and a fixed resource bound."""
    h, w, channels = pixels.shape
    if channels != 3 or h * w > 4_000_000 or pixels.dtype != np.uint8:
        return None
    plane = pixels.min(axis=2)
    lo, hi = int(plane.min()), int(plane.max())
    if lo == hi:
        return None
    scale = np.rint((plane.astype(np.float32)-lo) * (255./(hi-lo))).astype(np.uint8)
    return np.repeat(scale[:, :, None], 3, axis=2)


def checked(lines, shape):
    h, w = shape[:2]
    if not lines:
        return False
    for polygon, text, confidence in lines:
        quad = np.asarray(polygon, dtype=np.float64)
        if (quad.shape != (4, 2) or not np.isfinite(quad).all()
                or (quad < 0).any() or (quad > [w, h]).any()
                or not text.strip() or not .5 <= float(confidence) <= 1.):
            return False
    return True


def read_scan(raw, engine=None):
    """Return baseline, candidate, receipt. Original parser quotas and failures remain in force."""
    engine = engine or _ocr()
    cache = []

    def first(pixels):
        result = engine(pixels)
        cache.append((sha(pixels.tobytes()), result))
        return result

    before = parse_pdf(raw, ocr_engine=first)
    if set(before.failures) != {"empty_scan"}:
        return before, before, []
    with fitz.open(stream=raw, filetype="pdf") as source:
        eligibility = [(p.number + 1, not any("".join(chr(v[0]) for v in run["chars"]).strip()
                                             for run in p.get_texttrace()))
                       for p in source if p.get_image_info()]
    sequence = iter(zip(eligibility, cache, strict=True))
    events = []

    def second(pixels):
        (page, eligible), (digest, prior) = next(sequence)
        if digest != sha(pixels.tobytes()):
            raise ValueError("Raster changed between parses")
        if prior[0] or not eligible:
            return prior
        event = {"page":page, "input":digest, "accepted":False}
        events.append(event)
        frame = normalized_pixels(pixels)
        if frame is None:
            return prior
        event["stretched"] = sha(frame.tobytes())
        try:
            lines, _ = engine(frame)
            if not checked(lines, pixels.shape):
                return prior
        except (ValueError, TypeError, RuntimeError, OverflowError) as exc:
            event["error"] = type(exc).__name__
            return prior
        event.update(accepted=True, lines=len(lines))
        return lines, None

    after = parse_pdf(raw, ocr_engine=second)
    if next(sequence, None) is not None:
        raise ValueError("Unconsumed page cache")
    if after.failures:
        return before, before, events
    after.validate()
    if any(atom.reversible for atom in after.atoms if atom.native.get("type") == "pdf_ocr"):
        raise ValueError("OCR must stay ineligible for edits")
    return before, replace(after, views={**after.views, "contrast_retry":events}), events
