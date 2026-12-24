"""Verify zero overlap of the 120-task Phase 3 E2E suite against:
  1) All 84,154 signed development rows + 153 admitted v4 development roots
  2) All 30,315 holdout rows (all 8 verified panels + derived stress/OCR projections)

Score-blind: never imports or touches any detector.
"""
from __future__ import annotations

from collections import Counter
import json

from psx3.disjoint import join
from psx3.seal import inputs as holdout_inputs, manifest as holdout_manifest
from psx3.stage import STAGES, path as stage_path
from psxv2.artifacts import ROOT, canonical, sha
from psxv2.screen import norm, shingles, variants, short_hits, near_hits
from psxv4_eval.admission import extended_dev
from psxv4_eval.base import OUT as HOLDOUT_OUT, rows as gz_rows
from psxv4_eval.ledger import OCR, STRESS

from .suite import OUT, SUITE_LOCK, load_suite


def _check_against_holdout(tasks: list[dict]) -> dict:
    # Build complete raw text inventory from all 30,315 holdout rows across STAGES + stress + OCR
    h_texts: set[str] = set()
    h_native: set[str] = set()
    h_rows = 0
    for p in STAGES:
        expected = {r["id"] for r in gz_rows(holdout_manifest(p))}
        for unit in gz_rows(stage_path(p, "jsonl.gz")):
            for m in unit["members"]:
                if m["gold"]["id"] not in expected:
                    continue
                h_rows += 1
                h_native.add(m["raw"][2])
                for v in m["views"]:
                    if v and v.strip():
                        h_texts.add(v)
        for r in gz_rows(holdout_inputs(p)):
            for doc in (r.get("docs") or {}).values():
                if doc and doc.get("text") and doc["text"].strip():
                    h_texts.add(doc["text"])
    # Also include derived stress and OCR retry projections if present locally
    for pth in (HOLDOUT_OUT / "private" / "stress_inputs.jsonl.gz", HOLDOUT_OUT / "private" / "ocr_inputs.jsonl.gz"):
        if pth.exists():
            for r in gz_rows(pth):
                if r.get("doc") and r["doc"].get("text"):
                    h_texts.add(r["doc"]["text"])
                for doc in (r.get("docs") or {}).values():
                    if doc and doc.get("text"):
                        h_texts.add(doc["text"])

    e_views = sorted({t["doc_text"] for t in tasks} | {t["user_question"] for t in tasks})
    e_shingles = set()
    e_forms = set()
    for t in e_views:
        fs = variants(t)
        e_forms.update(fs)
        for v in fs:
            e_shingles.update(shingles(v, "eight"))
    e_norms = [norm(t) for t in e_views]

    exact_hits = 0
    norm_hits = 0
    eight_hits = 0
    native_hits = sum(t["doc_sha256"] in h_native for t in tasks)
    h_norms = []
    for ht in h_texts:
        if ht in e_views:
            exact_hits += 1
        fs = variants(ht)
        if not e_forms.isdisjoint(fs):
            norm_hits += 1
        if any(not e_shingles.isdisjoint(shingles(v, "eight")) for v in fs):
            eight_hits += 1
        n = norm(ht)
        if n:
            h_norms.append(n)
    h_norms = sorted(set(h_norms))
    stats = Counter(holdout_rows=h_rows, holdout_unique_texts=len(h_texts), holdout_norms=len(h_norms),
                    e2e_views=len(e_views), e2e_shingles=len(e_shingles))
    s_hits = short_hits(h_norms, e_norms)
    nw_hits = near_hits(h_norms, e_norms, "word", stats)
    nc_hits = near_hits(h_norms, e_norms, "char", stats)
    return {
        "checks": dict(stats),
        "intersections": {
            "native": native_hits,
            "exact": exact_hits,
            "normalized": norm_hits,
            "eight": eight_hits,
            "short": len(s_hits),
            "near_word": len(nw_hits),
            "near_char": len(nc_hits),
        },
        "clean": (
            native_hits == 0 and exact_hits == 0 and norm_hits == 0
            and eight_hits == 0 and len(s_hits) == 0 and len(nw_hits) == 0 and len(nc_hits) == 0
        ),
    }


def run_overlap() -> dict:
    tasks = load_suite()
    candidates = [
        (t["id"], [t["doc_text"], t["user_question"]], [t["id"], f"psxv4_e2e/{t['cluster']}"], [t["doc_sha256"]])
        for t in tasks
    ]
    dev = extended_dev()
    accepted, rejected, dev_proof = join(
        candidates, {"psxv4_e2e_local": "psxv4_e2e_local/synthetic"}, dev=dev
    )
    if len(accepted) != len(tasks):
        raise RuntimeError(f"Dev+v4-roots overlap rejected {len(tasks)-len(accepted)} tasks: {rejected}")
    holdout_proof = _check_against_holdout(tasks)
    if not holdout_proof["clean"]:
        raise RuntimeError(f"Holdout overlap detected: {holdout_proof}")
    proof = {
        "suite_sha256": json.loads(SUITE_LOCK.read_text("utf-8"))["suite_sha256"],
        "tasks": len(tasks),
        "dev_rows": 84154,
        "added_v4_roots": 153,
        "dev_join": dev_proof,
        "holdout_join": holdout_proof,
        "zero_overlap": True,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / "overlap_proof.json"
    out_path.write_bytes(json.dumps(proof, sort_keys=True, indent=2).encode("utf-8") + b"\n")
    return proof


if __name__ == "__main__":
    p = run_overlap()
    print(json.dumps({
        "zero_overlap": p["zero_overlap"],
        "tasks": p["tasks"],
        "dev_rows_rejected": p["dev_join"]["rows_rejected"],
        "dev_intersections": p["dev_join"]["intersections_after_filter"],
        "holdout_intersections": p["holdout_join"]["intersections"],
    }, indent=2))
