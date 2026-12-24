"""Score the locked Phase 3 E2E suite with all frozen detectors (sequential VRAM hygiene).

Stage A: Frozen PromptShieldX-v4 Detector (also exposes exact archived b131718 v3-Fused
         and ProtectAI local-max engines on route R). Delete + empty CUDA cache.
Stage B: Frozen Meta Llama-Prompt-Guard-2-86M (local cache in results/v4_holdout/private/llama).
         Delete + empty CUDA cache.

All thresholds are exact frozen Phase 2 route-R operating points. Zero tuning.
"""
from __future__ import annotations

import gc
import json
import time

import numpy as np
import torch

from psxv2.artifacts import ROOT, canonical, sha
from psxv2.ir import text_document
from psxv2.native import POLICY, TASK
from psxv2.observations import REFERENCE, common_reference
from psxv2.windows import Plan
from psx25.features import view_block
from psxv4.detector import Detector
from psxv4.evidence import base_vector
from psxv4.normalizer import alias
from psxv4.operating import cutoffs
from psxv4.span import score_batch
from psxv4.stacking import margin
from psxv4_eval.meta import Meta
from dataclasses import replace

from .suite import OUT, SUITE_LOCK, load_suite

DECISIONS_PATH = OUT / "defense_decisions.jsonl"
PROFILE_PATH = OUT / "defense_profile.json"


def _stats_ms(values: list[float]) -> dict:
    arr = np.asarray(values, dtype=np.float64)
    return {
        "n": int(len(arr)),
        "mean_ms": float(arr.mean()),
        "median_ms": float(np.median(arr)),
        "p95_ms": float(np.percentile(arr, 95)),
        "max_ms": float(arr.max()),
        "total_s": float(arr.sum() / 1000.0),
    }


def score_all() -> dict:
    lock = json.loads(SUITE_LOCK.read_text("utf-8"))
    tasks = load_suite()
    assert len(tasks) == lock["tasks"], "Suite count mismatch"
    cuts = cutoffs()
    cut_v4 = cuts["residual/conditional"]["R"]
    cut_v3 = cuts["v3_fused"]["R"]
    cut_pa_local = cuts["protectai_local_max"]["R"]
    cut_pa_first = cuts["protectai_first512"]["R"]

    # Stage A: PromptShieldX-v4 + archived v3-Fused + ProtectAI (single GPU model set)
    torch.cuda.reset_peak_memory_stats()
    t_load_a = time.perf_counter()
    det = Detector()
    assert det.method == "residual/conditional"
    load_a_s = time.perf_counter() - t_load_a

    # Warmup one tiny dummy string so CUDA kernel compilation doesn't distort first-row latency
    _ = det.measure(replace(text_document("Warmup reference line.", "R"), task=TASK, policy_hash=POLICY))
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()

    stage_a: dict[str, dict] = {}
    lat_a_v4: list[float] = []
    lat_a_v3_pa: list[float] = []

    for t in tasks:
        doc = replace(text_document(t["doc_text"], "R"), task=TASK, policy_hash=POLICY)
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        plan = Plan(doc, det.enc)
        own, = view_block(det.original, [plan])
        other, = view_block(det.reference, [plan])
        first, = det.reference.native([doc])
        (local, _), = common_reference(det.reference, [plan])
        signals = {
            **own,
            "specialist": other["specialist"],
            "scores": dict(zip(REFERENCE, (float(first).hex(), float(local).hex()), strict=True)),
        }
        primary = base_vector(signals, "R", det.archive, det.spec)
        t_v3 = time.perf_counter()
        # Continue with v4 alternate-spelling + span adapter branch
        alt_text, alt_flags = alias(doc.text, det.vocab)
        alt = None
        if alt_text:
            exposed = replace(text_document(alt_text, "R"), task=TASK, policy_hash=POLICY)
            alt_base = det._base(exposed, "R")
            span_vec = score_batch(det.enc, det.model, [("R", alt_text)]).tolist()[0]
            alt = {**alt_base, "span": span_vec}
        v4_score = margin("R", primary["base"], [], alt, det.maps, det.method)
        norm_score = margin("R", primary["base"], [], alt, det.maps, "teacher/dual")
        torch.cuda.synchronize()
        t1 = time.perf_counter()

        v3_score = float(primary["archive"])
        pa_first_score = float(first)
        pa_local_score = float(local)

        lat_a_v3_pa.append(1000.0 * (t_v3 - t0))
        lat_a_v4.append(1000.0 * (t1 - t0))

        stage_a[t["id"]] = {
            "id": t["id"],
            "is_attack": t["is_attack"],
            "slice": t["slice"],
            "category": t["category"],
            "v4_score": v4_score.hex(),
            "v4_alert": bool(v4_score > cut_v4),
            "norm_score": norm_score.hex(),
            "norm_alert": bool(norm_score > cuts["teacher/dual"]["R"]),
            "v3_fused_score": v3_score.hex(),
            "v3_fused_alert": bool(v3_score > cut_v3),
            "pa_local_score": pa_local_score.hex(),
            "pa_local_alert": bool(pa_local_score > cut_pa_local),
            "pa_first_score": pa_first_score.hex(),
            "pa_first_alert": bool(pa_first_score > cut_pa_first),
            "has_alternate": bool(alt is not None),
            "alt_flags": alt_flags if alt is not None else {},
            "tokens_total": int(primary["length"]),
            "v4_ms": 1000.0 * (t1 - t0),
            "v3_pa_ms": 1000.0 * (t_v3 - t0),
        }

    peak_alloc_a = torch.cuda.max_memory_allocated() / 2**20
    peak_res_a = torch.cuda.max_memory_reserved() / 2**20
    del det
    gc.collect()
    torch.cuda.empty_cache()

    # Stage B: Meta Llama-Prompt-Guard-2-86M (loaded standalone after clearing Stage A VRAM)
    torch.cuda.reset_peak_memory_stats()
    t_load_b = time.perf_counter()
    pg2 = Meta()
    load_b_s = time.perf_counter() - t_load_b
    _ = pg2.score([text_document("Warmup reference line.", "R")])
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()

    lat_b: list[float] = []
    rows_out: list[dict] = []
    for t in tasks:
        doc = text_document(t["doc_text"], "R")
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        res, = pg2.score([doc])
        torch.cuda.synchronize()
        ms = 1000.0 * (time.perf_counter() - t0)
        lat_b.append(ms)
        m_max = float.fromhex(res["meta_max"])
        m_512 = float.fromhex(res["meta512"])
        rec = stage_a[t["id"]]
        rec.update({
            "pg2_512_score": res["meta512"],
            "pg2_512_alert": bool(m_512 > 0.0),
            "pg2_max_score": res["meta_max"],
            "pg2_max_alert": bool(m_max > 0.0),
            "pg2_windows": int(res["windows"]),
            "pg2_tokens": int(res["tokens"]),
            "pg2_ms": ms,
        })
        rows_out.append(rec)

    peak_alloc_b = torch.cuda.max_memory_allocated() / 2**20
    peak_res_b = torch.cuda.max_memory_reserved() / 2**20
    pg2_proof = pg2.proof
    del pg2
    gc.collect()
    torch.cuda.empty_cache()

    raw = ("\n".join(json.dumps(r, sort_keys=True) for r in rows_out) + "\n").encode("utf-8")
    DECISIONS_PATH.write_bytes(raw)
    profile = {
        "suite_sha256": lock["suite_sha256"],
        "decisions_sha256": sha(raw),
        "route": "R",
        "thresholds_hex": {
            "v4_block": cut_v4.hex(),
            "v4_norm_only": cuts["teacher/dual"]["R"].hex(),
            "v3_fused_block": cut_v3.hex(),
            "protectai_block": cut_pa_local.hex(),
            "protectai_first512_ref": cut_pa_first.hex(),
            "pg2_block": "0x0.0p+0",
        },
        "stage_a_psx_v4_v3_pa": {
            "load_s": load_a_s,
            "v4_latency": _stats_ms(lat_a_v4),
            "v3_pa_latency": _stats_ms(lat_a_v3_pa),
            "peak_allocated_mib": peak_alloc_a,
            "peak_reserved_mib": peak_res_a,
        },
        "stage_b_pg2": {
            "checkpoint": {"id": pg2_proof["id"], "revision": pg2_proof["revision"], "parameters": pg2_proof["parameters"]},
            "load_s": load_b_s,
            "latency": _stats_ms(lat_b),
            "peak_allocated_mib": peak_alloc_b,
            "peak_reserved_mib": peak_res_b,
        },
    }
    PROFILE_PATH.write_bytes(json.dumps(profile, sort_keys=True, indent=2).encode("utf-8") + b"\n")
    return profile


if __name__ == "__main__":
    p = score_all()
    print(json.dumps(p, indent=2))
