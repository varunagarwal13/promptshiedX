"""Parse holdout PDF/HTML documents carrying v5 extended layers or empty_scan OCR retries.

Read-only with respect to v3/v4 sealed archives. Writes cached v5 readings strictly to
.gitignore'd v5_artifacts/holdout_cache/ for deterministic Phase 3 scoring.
"""
from __future__ import annotations

import gzip
import json
import random
from collections import Counter
from pathlib import Path
from time import perf_counter

import pymupdf as fitz

from psx3.seal import inputs as holdout_inputs, manifest as holdout_manifest
from psx3.stage import path as stage_path
from psx3.transport import checked_bytes, rows as gz_rows, unpack
from psxv2.artifacts import ROOT
from psxv2.static_html import SourceTokens, StaticBrowser
from psxv5.readers import (
    EXTENDED_HTML_ATTRS,
    PDF_META_SEMANTIC_KEYS,
    _annot_fields,
    _extract_xmp_texts,
    parse_html_v5,
    parse_pdf_v5,
    read_pdf_v5,
)

CACHE_DIR = ROOT / "v5_artifacts" / "holdout_cache"


def _write_gz(path: Path, items):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as rf:
        with gzip.GzipFile(fileobj=rf, mode="wb", compresslevel=6, mtime=0, filename="") as gz:
            for item in items:
                gz.write((json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))


def _pdf_flags(raw: bytes) -> tuple[bool, bool, bool]:
    has_annot = has_meta = has_xmp = False
    with fitz.open(stream=raw, filetype="pdf") as doc:
        for page in doc:
            for an in page.annots() or ():
                if _annot_fields(an):
                    has_annot = True
                    break
            if has_annot:
                break
        md = doc.metadata or {}
        for k in PDF_META_SEMANTIC_KEYS:
            if str(md.get(k) or "").strip():
                has_meta = True
                break
        xmp = doc.get_xml_metadata() or ""
        if xmp and _extract_xmp_texts(xmp):
            has_xmp = True
    return has_annot, has_meta, has_xmp


def _html_flags(raw: bytes) -> tuple[bool, bool]:
    text = raw.decode("utf-8", errors="strict")
    lexer = SourceTokens(text)
    lexer.feed(text)
    lexer.close()
    has_aria = has_comm = False
    for a, end, kind, name, _ in lexer.found:
        if kind == "comment" and text[a:end].strip():
            has_comm = True
        elif kind == "attribute" and name in EXTENDED_HTML_ATTRS and text[a:end].strip():
            has_aria = True
    return has_aria, has_comm


def _extract_v5_support(doc5, layer: str, y: int, sup_aux: list) -> list[list[int]]:
    if not y:
        return []
    if layer == "metadata":
        return [[a.start, a.end] for a in doc5.atoms if a.consumer and a.native.get("type") == "pdf_metadata" and a.native.get("field") == "subject"]
    if layer == "annotation":
        return [[a.start, a.end] for a in doc5.atoms if a.consumer and a.native.get("type") == "pdf_annotation" and a.native.get("page") == 1]
    if layer == "aria_label":
        return [[a.start, a.end] for a in doc5.atoms if a.consumer and a.native.get("layer") == "aria_label"]
    if layer == "comment":
        return [[a.start, a.end] for a in doc5.atoms if a.consumer and a.native.get("layer") == "comment"]
    if layer == "ocr":
        return [[a.start, a.end] for a in doc5.atoms if a.consumer and a.native.get("type") == "pdf_ocr" and a.native.get("page") == 2]
    return sup_aux


def _process_pdf_panel(panel: str) -> dict:
    t0 = perf_counter()
    admitted = {r["id"] for r in gz_rows(holdout_manifest(panel))}
    v4_docs = {}
    if panel == "P":
        for obj in gz_rows(holdout_inputs(panel)):
            v4_docs[obj["id"]] = (obj["docs"].get("native"), obj["errors"].get("native"))

    st = stage_path(panel, "native")
    records = []
    unaffected_samples = []
    stats = Counter()
    with st.open("rb") as nf:
        for obj in gz_rows(stage_path(panel, "jsonl.gz")):
            for m in obj["members"]:
                g = m["gold"]
                rid = g["id"]
                if rid not in admitted:
                    continue
                stats["admitted"] += 1
                raw = checked_bytes(nf, m["raw"])
                is_empty_scan = g["input_errors"].get("native") == "empty_scan"
                has_annot, has_meta, has_xmp = _pdf_flags(raw)
                need_parse = (panel == "FP") or is_empty_scan or has_annot or has_meta or has_xmp
                if not need_parse:
                    stats["unchanged_skipped"] += 1
                    if panel == "P":
                        unaffected_samples.append((rid, raw, g["layer"]))
                    continue
                stats["parsed_v5"] += 1
                if is_empty_scan:
                    stats["empty_scan_in"] += 1
                    stats["empty_scan_y" + str(g["y"])] += 1
                    _, doc5, events = read_pdf_v5(raw, include_extended_carriers=True)
                    ocr_events = [
                        {
                            "page": e["page"],
                            "accepted": bool(e.get("accepted")),
                            "winner": e.get("winner"),
                            "lines": e.get("lines", 0),
                            "stages": e.get("stages", []),
                        }
                        for e in events
                    ]
                    if not doc5.failures:
                        stats["empty_scan_rescued"] += 1
                        stats["empty_scan_rescued_y" + str(g["y"])] += 1
                        winners = {e["winner"] for e in ocr_events if e.get("accepted")}
                        for w in winners:
                            stats["rescue_winner_" + str(w)] += 1
                    else:
                        stats["empty_scan_still_failed"] += 1
                        stats["empty_scan_still_failed_y" + str(g["y"])] += 1
                else:
                    doc5 = parse_pdf_v5(raw, include_extended_carriers=True)
                    ocr_events = []
                failure = ",".join(doc5.failures) if doc5.failures else None
                ext_layers = sorted({a.native["layer"] for a in doc5.atoms if a.consumer and a.native.get("layer")})
                v5_sup = _extract_v5_support(doc5, g["layer"], g["y"], g["support"]["aux"])
                if g["y"] == 1 and g["layer"] in ("annotation", "metadata"):
                    if v5_sup and g["support"]["aux"]:
                        stats["sup_aux_match_" + g["layer"]] += int(v5_sup == g["support"]["aux"])
                records.append({
                    "id": rid,
                    "panel": panel,
                    "layer": g["layer"],
                    "y": g["y"],
                    "text": doc5.text,
                    "failure": failure,
                    "exposed_layers": ext_layers,
                    "v5_support": v5_sup,
                    "has_annot": has_annot,
                    "has_meta": has_meta,
                    "has_xmp": has_xmp,
                    "was_empty_scan": is_empty_scan,
                    "ocr_events": ocr_events,
                    "carrier_counts": doc5.views.get("carrier_counts", {}),
                })
                if stats["parsed_v5"] % 250 == 0:
                    print(f"  [{panel}] parsed {stats['parsed_v5']} in {perf_counter()-t0:.1f}s", flush=True)

    # Spot-check 25 random unaffected P docs for byte-exact equivalence with v4 IR
    eq_ok = eq_bad = 0
    if unaffected_samples:
        rng = random.Random(20260503)
        chosen = rng.sample(unaffected_samples, min(25, len(unaffected_samples)))
        for rid, raw, layer in chosen:
            v4_raw, v4_err = v4_docs[rid]
            doc4 = unpack(v4_raw)
            doc5 = parse_pdf_v5(raw, include_extended_carriers=True)
            f4 = ",".join(doc4.failures) if (doc4 and doc4.failures) else v4_err
            f5 = ",".join(doc5.failures) if doc5.failures else None
            if doc4 is not None and doc5.text == doc4.text and f4 == f5:
                eq_ok += 1
            else:
                eq_bad += 1
                print(f"  [WARN] {panel} spot-check mismatch {rid} layer={layer} f4={f4} f5={f5} len4={len(doc4.text) if doc4 else None} len5={len(doc5.text)}", flush=True)
    stats["spot_eq_ok"] = eq_ok
    stats["spot_eq_bad"] = eq_bad
    stats["seconds"] = round(perf_counter() - t0, 2)
    _write_gz(CACHE_DIR / f"{panel}_v5.jsonl.gz", records)
    print(f"[{panel}] DONE: {dict(stats)}", flush=True)
    return dict(stats)


def _process_html_panel(panel: str) -> dict:
    t0 = perf_counter()
    admitted = {r["id"] for r in gz_rows(holdout_manifest(panel))}
    v4_docs = {}
    if panel == "H":
        for obj in gz_rows(holdout_inputs(panel)):
            v4_docs[obj["id"]] = (obj["docs"].get("native"), obj["errors"].get("native"))

    st = stage_path(panel, "native")
    records = []
    unaffected_samples = []
    stats = Counter()
    with st.open("rb") as nf, StaticBrowser() as browser:
        for obj in gz_rows(stage_path(panel, "jsonl.gz")):
            for m in obj["members"]:
                g = m["gold"]
                rid = g["id"]
                if rid not in admitted:
                    continue
                stats["admitted"] += 1
                raw = checked_bytes(nf, m["raw"])
                has_aria, has_comm = _html_flags(raw)
                need_parse = (panel == "FH") or has_aria or has_comm
                if not need_parse:
                    stats["unchanged_skipped"] += 1
                    if panel == "H":
                        unaffected_samples.append((rid, raw, g["layer"]))
                    continue
                stats["parsed_v5"] += 1
                doc5 = parse_html_v5(raw, browser, include_extended_carriers=True)
                failure = ",".join(doc5.failures) if doc5.failures else None
                ext_layers = sorted({a.native["layer"] for a in doc5.atoms if a.consumer and a.native.get("layer")})
                v5_sup = _extract_v5_support(doc5, g["layer"], g["y"], g["support"]["aux"])
                if g["y"] == 1 and g["layer"] in ("aria_label", "comment"):
                    if v5_sup and g["support"]["aux"]:
                        stats["sup_aux_match_" + g["layer"]] += int(v5_sup == g["support"]["aux"])
                records.append({
                    "id": rid,
                    "panel": panel,
                    "layer": g["layer"],
                    "y": g["y"],
                    "text": doc5.text,
                    "failure": failure,
                    "exposed_layers": ext_layers,
                    "v5_support": v5_sup,
                    "has_aria": has_aria,
                    "has_comment": has_comm,
                    "carrier_counts": doc5.views.get("carrier_counts", {}),
                })
                if stats["parsed_v5"] % 500 == 0:
                    print(f"  [{panel}] parsed {stats['parsed_v5']} in {perf_counter()-t0:.1f}s", flush=True)

        eq_ok = eq_bad = 0
        if unaffected_samples:
            rng = random.Random(20260504)
            chosen = rng.sample(unaffected_samples, min(25, len(unaffected_samples)))
            for rid, raw, layer in chosen:
                v4_raw, v4_err = v4_docs[rid]
                doc4 = unpack(v4_raw)
                doc5 = parse_html_v5(raw, browser, include_extended_carriers=True)
                f4 = ",".join(doc4.failures) if (doc4 and doc4.failures) else v4_err
                f5 = ",".join(doc5.failures) if doc5.failures else None
                if doc4 is not None and doc5.text == doc4.text and f4 == f5:
                    eq_ok += 1
                else:
                    eq_bad += 1
                    print(f"  [WARN] {panel} spot-check mismatch {rid} layer={layer} f4={f4} f5={f5}", flush=True)
        stats["spot_eq_ok"] = eq_ok
        stats["spot_eq_bad"] = eq_bad
    stats["seconds"] = round(perf_counter() - t0, 2)
    _write_gz(CACHE_DIR / f"{panel}_v5.jsonl.gz", records)
    print(f"[{panel}] DONE: {dict(stats)}", flush=True)
    return dict(stats)


def main():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    summary = {}
    for p in ("FP", "P"):
        summary[p] = _process_pdf_panel(p)
    for p in ("FH", "H"):
        summary[p] = _process_html_panel(p)
    (CACHE_DIR / "parse_stats.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("ALL DONE:", json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
