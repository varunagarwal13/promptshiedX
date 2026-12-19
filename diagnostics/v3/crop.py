"""Opt-in diagnostic for valid but empty scans. Never installed in the frozen gateway."""

from dataclasses import replace

import numpy as np
from PIL import Image

from psxv2.pdf import _ocr, parse_pdf


def retry(pixels, engine):
    # Bound additional memory independently of the original raster quota.
    h, w = pixels.shape[:2]
    if h * w > 4_000_000:
        return None
    mask = np.min(pixels, axis=2) < 240
    ys, xs = np.flatnonzero(mask.any(axis=1)), np.flatnonzero(mask.any(axis=0))
    if len(ys) < 4 or len(xs) < 4:
        return None
    x, y = int(xs[0]), int(ys[0])
    width, height = int(xs[-1]) + 1 - x, int(ys[-1]) + 1 - y
    if width * height > h * w // 2 or (2 * width + 64) * (2 * height + 64) > 4_000_000:
        return None
    crop = Image.fromarray(pixels[y : y + height, x : x + width]).resize(
        (2 * width, 2 * height), Image.Resampling.BICUBIC
    )
    frame = np.pad(np.asarray(crop), ((32, 32), (32, 32), (0, 0)), constant_values=255)
    lines, _ = engine(frame)
    if not lines:
        return None
    mapped = []
    for polygon, text, confidence in lines:
        coords = (np.asarray(polygon, dtype=float) - 32) / 2 + [x, y]
        if (
            coords.shape != (4, 2)
            or not np.isfinite(coords).all()
            or not text.strip()
            or not 0.5 <= float(confidence) <= 1
            or (coords < 0).any()
            or (coords > [w, h]).any()
        ):
            return None
        mapped.append([coords.tolist(), text, float(confidence)])
    return mapped


def read_pdf(raw, engine=None):
    cache = []

    def first(pixels):
        value = (engine or _ocr())(pixels)
        cache.append(value)
        return value

    before = parse_pdf(raw, ocr_engine=first)
    if set(before.failures) != {"empty_scan"}:
        return before, before, []
    # Replay only pages where the frozen empty_scan predicate was true.
    import pymupdf as fitz

    with fitz.open(stream=raw, filetype="pdf") as d:
        flags = [
            (
                p.number + 1,
                not any(
                    "".join(chr(z[0]) for z in r["chars"]).strip()
                    for r in p.get_texttrace()
                ),
            )
            for p in d
            if p.get_image_info()
        ]
    assert len(cache) == len(flags)
    pending = iter(zip(flags, cache, strict=True))
    log = []

    def second(pixels):
        (page, eligible), item = next(pending)
        if item[0] or not eligible:
            return item
        try:
            lines = retry(pixels, engine or _ocr())
        except (RuntimeError, ValueError, TypeError, OverflowError) as e:
            log.append(dict(page=page, error=type(e).__name__))
            return item
        log.append(dict(page=page, lines=len(lines or [])))
        return (lines, None) if lines else item

    after = parse_pdf(raw, ocr_engine=second)
    assert next(pending, None) is None
    if after.failures:
        return before, before, log
    after.validate()
    return before, replace(after, views={**after.views, "crop_retry": log}), log
