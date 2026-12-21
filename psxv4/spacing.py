"""Restore spaces on an empty-scan retry only, retaining the original line polygons."""
from __future__ import annotations

from pathlib import Path
import re
import cv2
import numpy as np

from psxv2.artifacts import ROOT, canonical, read, sha, sha_path
from psxv2.pdf import _ocr
from psxv2.screen import norm

from .optics import checked, read_scan

DEV = ROOT/"results"/"v4_dev"


def widen(pixels, poly):
    """Make a line crop with wider word gaps for recognition, without touching source geometry."""
    xy = np.asarray(poly)
    x, y = np.floor(xy.min(0)).astype(int)
    right, bottom = np.ceil(xy.max(0)).astype(int)
    crop = pixels[y:bottom, x:right]
    if crop.size == 0 or crop.shape[1] > 2048 or crop.shape[0] > 192:
        return None
    channel = crop.min(axis=2)
    _, binary = cv2.threshold(channel, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    occupied = np.flatnonzero(binary.any(0))
    if not len(occupied):
        return None
    rows = np.flatnonzero(binary.any(1))
    height = int(rows[-1] - rows[0] + 1)
    # Separate word gaps from inter-letter gaps using the crop's own histogram.
    widths = np.diff(occupied)-1
    gaps = widths[widths>0]
    if len(gaps) < 2 or max(gaps) == min(gaps):
        return None
    cutoff, _ = cv2.threshold(np.minimum(gaps,255).astype(np.uint8),0,255,
                              cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    at = occupied[:-1][widths > cutoff] + 1
    if not 0 < len(at) <= 80:
        return None
    amount = max(1, int(round(float(np.median(gaps[gaps>cutoff])))))
    if len(at)*amount + crop.shape[1] > 3072:
        return None
    blank = np.full((height,amount,3),255,np.uint8)
    parts = np.split(crop[rows[0]:rows[-1]+1],at,axis=1)
    expanded = [parts[0]]
    for part in parts[1:]:
        expanded.extend((blank,part))
    pad = max(1, height//4)
    return np.pad(np.hstack(expanded), ((pad,pad),(0,0),(0,0)), constant_values=255)


def refine(pixels, lines, recognizer):
    if not checked(lines,pixels.shape) or len(lines)>100:
        return lines
    result = []
    for poly, text, confidence in lines:
        changed = widen(pixels,poly)
        if changed is not None:
            readings, _ = recognizer([changed])
            t, prob = readings[0][:2]
            condense = lambda s: re.sub(r"\s+", "", s)
            if (condense(t) == condense(text) and len(t.split()) > len(text.split())
                    and .5 <= float(prob) <= 1):
                text, confidence = " ".join(t.split()), min(float(confidence),float(prob))
        result.append([poly,text,confidence])
    return result


def read_spaced(raw, engine=None):
    engine = engine or _ocr()
    # Cache the number of original OCR invocations, one per image-bearing page.
    import pymupdf as fitz
    if len(raw) > 10*1024*1024 or not raw.startswith(b"%PDF"):
        raise ValueError("Invalid PDF input")
    with fitz.open(stream=raw,filetype="pdf") as doc:
        if doc.needs_pass or not 0 < len(doc) <= 20:
            raise ValueError("Unsupported page count or encryption")
        first = sum(bool(page.get_image_info()) for page in doc)
    calls = 0

    def recognize(pixels):
        nonlocal calls
        calls += 1
        lines, times = engine(pixels)
        if calls > first and lines:
            lines = refine(pixels,lines,engine.text_rec)
        return lines,times

    return read_scan(raw,engine=recognize)


def extra_projections():
    from .manuals import manual_cases, transcription
    original = read(DEV/"round3_admission.json")
    inventory = {r["id"]:r for r in original["accepted"] if "reader" in r}
    for entry in manual_cases():
        key = entry["id"]
        if key not in inventory:
            continue
        before, after, log = read_spaced(entry["raster"])
        prior = inventory[key]["reader"]
        ref = entry["expected"]
        if (sha(entry["raster"]) != prior["raster_sha256"] or sha(ref) != prior["reference_sha256"]
                or transcription(before,ref) != prior["before"]):
            raise ValueError("Changed original scan or readout")
        details = {"id":key,"before":prior["before"],"contrast":prior["after"],
                   "after":transcription(after,ref),"events":log}
        texts = sorted({v for v in [ref, before.text,after.text] if norm(v)})
        yield (key, texts,[key],[prior["raster_sha256"]]), details


def admit():
    from psx3.development import verify
    from psx3.disjoint import join
    from .admission import sealed_reference
    from .coverage import write_record
    from .manuals import PUBLISHERS
    units = list(extra_projections())
    data = {item[0]:d for item,d in units}
    print("Grading scans", len(units), {stage:sum(d[stage]["exact"] for d in data.values())
                                       for stage in ("before","contrast","after")}, flush=True)
    passed, _, dev = join([item for item,_ in units], PUBLISHERS, dev=verify())
    ref, binding = sealed_reference()
    kept, _, check = join([item for item,_ in units if item[0] in passed],PUBLISHERS,dev=ref)
    if any(any(a["intersections_after_filter"].values()) or a["source_intersections"]
           for a in (dev,check)):
        raise ValueError("Overlapping reader cohort")
    write_record("round3_spacing.json", {
        "fold":"dev_val_only","parent":sha_path(DEV/"round3_admission.json"),
        "development":dev,"staging_bindings":binding,"holdout_exclusion":check,
        "protocol":sha_path(Path(__file__).with_name("SPACING.md")),
        "code":sha_path(Path(__file__)), "accepted":[data[k] for k in sorted(kept)],
    })
