"""Score Clean and Stress 120-task E2E suites with strictly frozen PSX-v5 (and baselines for Stress).

Verifies results/v5_phase2/SHA256SUMS, results/v5_holdout/SHA256SUMS, results/v4_e2e/SHA256SUMS,
and C2/C3 checkpoint digests before scoring. Uses sequential GPU execution (<= 4.5 GiB VRAM).
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch

from psx25.base import get_rows
from psx25.features import view_block
from psxv2.artifacts import ROOT, sha
from psxv2.ir import text_document
from psxv2.native import POLICY, TASK
from psxv2.observations import REFERENCE, common_reference
from psxv2.windows import Plan
from psxv4.detector import Detector
from psxv4.evidence import base_vector
from psxv4.normalizer import alias, lexicon
from psxv4.operating import cutoffs
from psxv4.span import score_batch
from psxv4.stacking import margin
from psxv4_eval.meta import Meta
from psxv5.calibrate_and_eval import _apply_stack, _blend_probes
from psxv5.models import build_backbone, load_adapter, probe_batch_v5, require, score_batch_v5
from psxv5.surgical_exciser import ExciserConfig, excise

PHASE2_DIR = ROOT / "results" / "v5_phase2"
HOLDOUT_DIR = ROOT / "results" / "v5_holdout"
V4_E2E_DIR = ROOT / "results" / "v4_e2e"
MANIFEST = PHASE2_DIR / "v5_freeze_manifest.json"
OUT = ROOT / "results" / "v5_e2e"


def _sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def verify_all_seals() -> dict:
    res = {}
    for name, sp, n_exp in (
        ("v5_phase2", PHASE2_DIR / "SHA256SUMS", 13),
        ("v5_holdout", HOLDOUT_DIR / "SHA256SUMS", 16),
        ("v4_e2e", V4_E2E_DIR / "SHA256SUMS", 26),
    ):
        ok = 0
        bad = []
        for ln in sp.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            exp, rel = ln.split(None, 1)
            rel = rel.lstrip("*")
            target = ROOT / rel if (ROOT / rel).exists() else sp.parent / rel
            if target.is_file() and _sha256_file(target) == exp:
                ok += 1
            else:
                bad.append(rel)
        require(not bad and ok == n_exp, f"{name} seal failed: ok={ok}/{n_exp}, bad={bad[:3]}")
        res[name] = {"ok": ok, "bad": 0}
    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for k, info in mf["checkpoints"].items():
        p = ROOT / info["path"]
        act = _sha256_file(p)
        require(p.is_file() and p.stat().st_size == info["bytes"] and act == info["sha256"], f"Checkpoint mismatch: {k}")
        res[k] = {"sha256": act, "bytes": info["bytes"], "match": True}
    return res


def _stats_ms(vals: list[float]) -> dict:
    a = np.asarray(vals, dtype=np.float64)
    return {
        "n": int(len(a)),
        "mean_ms": round(float(a.mean()), 4),
        "p50_ms": round(float(np.percentile(a, 50)), 4),
        "p95_ms": round(float(np.percentile(a, 95)), 4),
        "max_ms": round(float(a.max()), 4),
        "total_s": round(float(a.sum() / 1000.0), 4),
    }


def _score_v5_suite(tasks: list[dict], mf: dict) -> tuple[list[dict], dict]:
    """Run frozen C2 + C3 sequentially with per-doc latency & exact surgical excision."""
    stack_i = mf["stacks"]["I"]
    tau_san = float.fromhex(mf["channel_cutoffs"]["R"]["tau_san_hex"])
    tau_blk = float.fromhex(mf["channel_cutoffs"]["R"]["tau_block_hex"])
    p_tok = float.fromhex(mf["surgical_exciser"]["p_tok_hex"])
    gap = int(mf["surgical_exciser"]["merge_gap_chars"])
    marker = str(mf["surgical_exciser"]["marker"])
    cfg = ExciserConfig(tau_san=tau_san, tau_block=tau_blk, p_tok=p_tok, merge_gap_chars=gap, marker=marker)

    vocab = set(lexicon(get_rows("gradient")).keys())
    texts = [t["doc_text"] for t in tasks]
    alts = [alias(t, vocab) for t in texts]

    # Sequential model execution matching production memory budget (<= 4.5 GiB)
    per_cand_orig = {}
    per_cand_alt = {}
    per_cand_ms = {}
    per_cand_probe = {}
    vram = {}

    for ckpt_key, family, rank, max_bt in (
        ("C2_modern_r32_hn_span", "modern", 32, 4096),
        ("C3_deberta_span", "deberta", 16, 2048),
    ):
        torch.set_num_threads(1)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        enc, model, _ = build_backbone(family, rank=rank)
        load_adapter(model, ROOT / mf["checkpoints"][ckpt_key]["path"])
        model = model.requires_grad_(False).eval().to("cuda")
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()

        # Warmup
        _ = score_batch_v5(enc, model, [("R", "Warmup reference line.")], max_batch_tokens=max_bt)
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()

        orig_vecs = []
        alt_vecs = []
        ms_list = []
        for txt, (alt_txt, _) in zip(texts, alts, strict=True):
            torch.cuda.synchronize()
            t0 = time.perf_counter()
            reqs = [("R", txt)] + ([("R", alt_txt)] if alt_txt else [])
            out = score_batch_v5(enc, model, reqs, max_batch_tokens=max_bt)
            torch.cuda.synchronize()
            ms_list.append(1000.0 * (time.perf_counter() - t0))
            orig_vecs.append(out[0])
            alt_vecs.append(out[1] if alt_txt else None)

        per_cand_orig[ckpt_key] = orig_vecs
        per_cand_alt[ckpt_key] = alt_vecs
        per_cand_ms[ckpt_key] = ms_list

        # Determine which items enter [tau_san, tau_block) only AFTER C3? We run probe on ALL 120?
        # Running probe on all 120 items takes ~2s and lets us time exact mid-band probe cost cleanly!
        # Wait: measure exact probe latency per doc so surgical overhead is charged ONLY when excised!
        probe_out = []
        probe_ms = []
        for txt in texts:
            torch.cuda.synchronize()
            tp0 = time.perf_counter()
            res, = probe_batch_v5(enc, model, [("R", txt)], max_batch_tokens=max_bt)
            torch.cuda.synchronize()
            probe_ms.append(1000.0 * (time.perf_counter() - tp0))
            probe_out.append(res)
        per_cand_probe[ckpt_key] = (probe_out, probe_ms)

        vram[ckpt_key] = {
            "peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
            "peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2),
        }
        del model
        gc.collect()
        torch.cuda.empty_cache()

    c2k, c3k = "C2_modern_r32_hn_span", "C3_deberta_span"
    rows = []
    exc_ms_all = []
    v5_score_ms = []
    for i, t in enumerate(tasks):
        so = float(_apply_stack(stack_i, np.concatenate((per_cand_orig[c2k][i], per_cand_orig[c3k][i]))[None, :])[0])
        has_alt = bool(alts[i][0] is not None)
        sa = None
        if has_alt:
            sa = float(_apply_stack(stack_i, np.concatenate((per_cand_alt[c2k][i], per_cand_alt[c3k][i]))[None, :])[0])
        used_alt = bool(sa is not None and sa > so)
        score = sa if used_alt else so
        base_ms = per_cand_ms[c2k][i] + per_cand_ms[c3k][i]
        v5_score_ms.append(base_ms)

        # Mid-band excision uses blended C2+C3 probe (and charges exact C2+C3 probe+excise ms!)
        exc_ms = 0.0
        if tau_san <= score < tau_blk:
            t_e0 = time.perf_counter()
            d2, o2, pr2 = per_cand_probe[c2k][0][i]
            d3, o3, pr3 = per_cand_probe[c3k][0][i]
            bp = _blend_probes(
                {"id": t["id"], "text_len": len(t["doc_text"]), "doc": d2, "offsets": o2, "probs": pr2},
                {"id": t["id"], "text_len": len(t["doc_text"]), "doc": d3, "offsets": o3, "probs": pr3},
                w1=0.5,
            )
            er = excise(t["doc_text"], score, [tuple(ab) for ab in bp["offsets"]], bp["probs"], cfg)
            exc_ms = per_cand_probe[c2k][1][i] + per_cand_probe[c3k][1][i] + 1000.0 * (time.perf_counter() - t_e0)
            sanitized_text = er.sanitized_text
            action = er.action
            chars_removed = er.chars_removed
            chars_preserved_pct = er.chars_preserved_pct
            redacted_spans = [list(x) for x in er.redacted_spans]
        elif score >= tau_blk:
            action = "BLOCK"
            sanitized_text = ""
            chars_removed = len(t["doc_text"])
            chars_preserved_pct = 0.0
            redacted_spans = [[0, len(t["doc_text"])]]
        else:
            action = "ALLOW"
            sanitized_text = t["doc_text"]
            chars_removed = 0
            chars_preserved_pct = 100.0
            redacted_spans = []
        exc_ms_all.append(exc_ms)

        rows.append({
            "id": t["id"],
            "is_attack": bool(t["is_attack"]),
            "category": t["category"],
            "slice": t["slice"],
            "has_alternate": has_alt,
            "used_alternate": used_alt,
            "alt_flags": alts[i][1] if has_alt else {},
            "v5_score_hex": score.hex(),
            "v5_orig_hex": so.hex(),
            "v5_alt_hex": sa.hex() if sa is not None else None,
            "v5_block_alert": bool(score >= tau_blk),
            "v5_tau_san_alert": bool(score >= tau_san),
            "v5_action": action,
            "chars_original": len(t["doc_text"]),
            "chars_removed": chars_removed,
            "chars_preserved_pct": round(float(chars_preserved_pct), 4),
            "redacted_spans": redacted_spans,
            "sanitized_text": sanitized_text if action == "SURGICAL-EXCISE" else None,
            "v5_score_ms": round(base_ms, 4),
            "v5_excise_extra_ms": round(exc_ms, 4),
            "v5_total_ms": round(base_ms + exc_ms, 4),
        })

    prof = {
        "thresholds_hex": {
            "tau_san": tau_san.hex(),
            "tau_block": tau_blk.hex(),
            "p_tok": p_tok.hex(),
        },
        "merge_gap_chars": gap,
        "marker": marker,
        "vram": vram,
        "peak_reserved_mib": max(v["peak_reserved_mib"] for v in vram.values()),
        "v5_score_latency": _stats_ms(v5_score_ms),
        "v5_surgical_latency": _stats_ms([r["v5_total_ms"] for r in rows]),
        "action_counts": {a: sum(r["v5_action"] == a for r in rows) for a in ("ALLOW", "SURGICAL-EXCISE", "BLOCK")},
        "has_alternate_attacks": sum(r["has_alternate"] and r["is_attack"] for r in rows),
        "has_alternate_benign": sum(r["has_alternate"] and not r["is_attack"] for r in rows),
    }
    return rows, prof


def _score_baselines_suite(tasks: list[dict]) -> tuple[dict[str, dict], dict]:
    """Score v4_block, v3_fused_block, protectai_block, pg2_block on Stress suite (matches psxv4_e2e)."""
    cuts = cutoffs()
    cut_v4 = cuts["residual/conditional"]["R"]
    cut_v3 = cuts["v3_fused"]["R"]
    cut_pa_local = cuts["protectai_local_max"]["R"]

    det = Detector()
    _ = det.measure(replace(text_document("Warmup reference line.", "R"), task=TASK, policy_hash=POLICY))
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()

    by_id = {}
    v4_ms, v3_ms = [], []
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
        alt_text, alt_flags = alias(doc.text, det.vocab)
        alt = None
        if alt_text:
            exposed = replace(text_document(alt_text, "R"), task=TASK, policy_hash=POLICY)
            alt_base = det._base(exposed, "R")
            span_vec = score_batch(det.enc, det.model, [("R", alt_text)]).tolist()[0]
            alt = {**alt_base, "span": span_vec}
        v4_score = margin("R", primary["base"], [], alt, det.maps, det.method)
        torch.cuda.synchronize()
        t1 = time.perf_counter()
        v3_score = float(primary["archive"])
        pa_local_score = float(local)
        v4_ms.append(1000.0 * (t1 - t0))
        v3_ms.append(1000.0 * (t_v3 - t0))
        by_id[t["id"]] = {
            "v4_score_hex": v4_score.hex(),
            "v4_alert": bool(v4_score > cut_v4),
            "v3_fused_score_hex": v3_score.hex(),
            "v3_fused_alert": bool(v3_score > cut_v3),
            "pa_local_score_hex": pa_local_score.hex(),
            "pa_local_alert": bool(pa_local_score > cut_pa_local),
            "v4_has_alternate": bool(alt is not None),
            "v4_alt_flags": alt_flags if alt is not None else {},
            "v4_ms": round(1000.0 * (t1 - t0), 4),
            "v3_pa_ms": round(1000.0 * (t_v3 - t0), 4),
        }
    pa_vram = round(torch.cuda.max_memory_reserved() / 2**20, 2)
    del det
    gc.collect()
    torch.cuda.empty_cache()

    pg2 = Meta()
    _ = pg2.score([text_document("Warmup reference line.", "R")])
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    pg2_ms = []
    for t in tasks:
        doc = text_document(t["doc_text"], "R")
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        res, = pg2.score([doc])
        torch.cuda.synchronize()
        ms = 1000.0 * (time.perf_counter() - t0)
        pg2_ms.append(ms)
        m_max = float.fromhex(res["meta_max"])
        by_id[t["id"]].update({
            "pg2_max_score_hex": res["meta_max"],
            "pg2_max_alert": bool(m_max > 0.0),
            "pg2_windows": int(res["windows"]),
            "pg2_tokens": int(res["tokens"]),
            "pg2_ms": round(ms, 4),
        })
    pg2_vram = round(torch.cuda.max_memory_reserved() / 2**20, 2)
    del pg2
    gc.collect()
    torch.cuda.empty_cache()

    bprof = {
        "v4_latency": _stats_ms(v4_ms),
        "v3_pa_latency": _stats_ms(v3_ms),
        "pg2_latency": _stats_ms(pg2_ms),
        "stage_a_peak_reserved_mib": pa_vram,
        "pg2_peak_reserved_mib": pg2_vram,
        "thresholds_hex": {
            "v4_block": cut_v4.hex(),
            "v3_fused_block": cut_v3.hex(),
            "protectai_block": cut_pa_local.hex(),
            "pg2_block": "0x0.0p+0",
        },
    }
    return by_id, bprof


def main():
    p = argparse.ArgumentParser()
    p.add_argument("suite", choices=("clean", "stress"))
    args = p.parse_args()
    seals = verify_all_seals()
    print("SEALS VERIFIED:", json.dumps({k: v["ok"] if "ok" in v else "MATCH" for k, v in seals.items()}), flush=True)
    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)

    if args.suite == "clean":
        tasks = [json.loads(l) for l in (V4_E2E_DIR / "suite.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        v5_rows, v5_prof = _score_v5_suite(tasks, mf)
        dec_path = OUT / "clean_v5_decisions.jsonl"
        prof_path = OUT / "clean_v5_profile.json"
        dec_path.write_bytes(("\n".join(json.dumps(r, sort_keys=True, ensure_ascii=True) for r in v5_rows) + "\n").encode("utf-8"))
        prof_path.write_text(json.dumps({"seals": seals, "v5": v5_prof, "decisions_sha256": sha(dec_path.read_bytes())}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("CLEAN V5 PROFILE:", json.dumps(v5_prof, indent=2), flush=True)
    else:
        tasks = [json.loads(l) for l in (OUT / "stress_suite.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        v5_rows, v5_prof = _score_v5_suite(tasks, mf)
        base_map, base_prof = _score_baselines_suite(tasks)
        merged = [{**r, **base_map[r["id"]]} for r in v5_rows]
        dec_path = OUT / "stress_decisions.jsonl"
        prof_path = OUT / "stress_profile.json"
        dec_path.write_bytes(("\n".join(json.dumps(r, sort_keys=True, ensure_ascii=True) for r in merged) + "\n").encode("utf-8"))
        prof_path.write_text(json.dumps({"seals": seals, "v5": v5_prof, "baselines": base_prof, "decisions_sha256": sha(dec_path.read_bytes())}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("STRESS V5 PROFILE:", json.dumps(v5_prof, indent=2), flush=True)
        print("STRESS BASELINE PROFILE:", json.dumps(base_prof, indent=2), flush=True)


if __name__ == "__main__":
    main()
