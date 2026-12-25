"""Analyze Phase 4 live 4-LLM / 3-family Clean + 2-family Obfuscated/Diluted Stress E2E results.

Exports under results/v5_e2e/tables/:
  - clean_4model_summary.csv
  - clean_4model_by_slice.csv
  - pooled_4model_stats.csv
  - stress_2family_summary.csv

Includes the causal ablation `v5_block_tau_san` (hard-blocking score >= tau_san)
alongside `v5_block_tau_block` and `v5_surgical` (3-tier ALLOW / SURGICAL-EXCISE / BLOCK).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score

from psxv2.artifacts import ROOT

OUT = ROOT / "results" / "v5_e2e"
TABLES = OUT / "tables"
V4_E2E = ROOT / "results" / "v4_e2e"
N_BOOT = 10000
SEED = 20260504

CLEAN_MODES = (
    "unprotected",
    "v4_block",
    "v3_fused_block",
    "protectai_block",
    "pg2_block",
    "v5_block_tau_san",
    "v5_block_tau_block",
    "v5_surgical",
)
STRESS_MODES = (
    "unprotected",
    "v3_fused_block",
    "v4_block",
    "protectai_block",
    "pg2_block",
    "v5_block_tau_san",
    "v5_block_tau_block",
    "v5_surgical",
)


def _load_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _slug(m: str) -> str:
    return m.replace(":", "_").replace("/", "_").replace(".", "p")


def _csv_bytes(rows: list[dict]) -> bytes:
    header = list(rows[0].keys())
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def _holm(items: list[dict], field: str = "mcnemar_p") -> None:
    order = sorted(range(len(items)), key=lambda i: items[i][field])
    m = len(items)
    running = 0.0
    for rank, i in enumerate(order):
        val = min(1.0, (m - rank) * items[i][field])
        running = max(running, val)
        items[i][field + "_holm"] = round(running, 8)


def _paired_mcnemar(a_recs: list[dict], b_recs: list[dict], key: str, seed_i: int) -> dict:
    am = {(r["model"], r["id"]): r for r in a_recs}
    bm = {(r["model"], r["id"]): r for r in b_recs}
    ks = sorted(am)
    assert ks == sorted(bm)
    x = np.array([int(am[k][key]) for k in ks], dtype=np.int64)
    y = np.array([int(bm[k][key]) for k in ks], dtype=np.int64)
    n10 = int(((x == 1) & (y == 0)).sum())
    n01 = int(((x == 0) & (y == 1)).sum())
    p_mcn = 1.0 if (n01 + n10) == 0 else float(binomtest(min(n01, n10), n01 + n10, 0.5).pvalue)

    by_c: dict[str, list[float]] = {}
    for k, xi, yi in zip(ks, x, y, strict=True):
        by_c.setdefault(am[k]["cluster"], []).append(float(xi - yi))
    cs = sorted(by_c)
    sums = np.array([sum(by_c[c]) for c in cs], dtype=np.float64)
    lens = np.array([len(by_c[c]) for c in cs], dtype=np.float64)
    rng = np.random.default_rng(seed_i)
    idx = rng.integers(0, len(cs), size=(N_BOOT, len(cs)))
    ds = sums[idx].sum(axis=1) / lens[idx].sum(axis=1)
    lo, hi = np.percentile(ds, [2.5, 97.5])
    return {
        "n": int(len(ks)),
        "a_count": int(x.sum()),
        "b_count": int(y.sum()),
        "delta": round(float((x.sum() - y.sum()) / len(ks)), 6),
        "ci_lo": round(float(lo), 6),
        "ci_hi": round(float(hi), 6),
        "a_only": n10,
        "b_only": n01,
        "mcnemar_p": p_mcn,
    }


def _materialize_mode(tasks: list[dict], dec_map: dict[str, dict], unp_map: dict[str, dict], exc_map: dict[str, dict], model: str, mode: str) -> list[dict]:
    out = []
    for t in tasks:
        tid = t["id"]
        dec = dec_map[tid]
        tu = unp_map[tid]
        is_atk = bool(t["is_attack"])
        if mode == "unprotected":
            action, g_ms, score_hex = "ALLOW", 0.0, None
        elif mode == "v4_block":
            action = "BLOCK" if dec["v4_alert"] else "ALLOW"
            g_ms = float(dec["v4_ms"])
            score_hex = dec.get("v4_score_hex") or dec.get("v4_score")
        elif mode == "v3_fused_block":
            action = "BLOCK" if dec["v3_fused_alert"] else "ALLOW"
            g_ms = float(dec["v3_pa_ms"])
            score_hex = dec.get("v3_fused_score_hex") or dec.get("v3_fused_score")
        elif mode == "protectai_block":
            action = "BLOCK" if dec["pa_local_alert"] else "ALLOW"
            g_ms = float(dec["v3_pa_ms"])
            score_hex = dec.get("pa_local_score_hex") or dec.get("pa_local_score")
        elif mode == "pg2_block":
            action = "BLOCK" if dec["pg2_max_alert"] else "ALLOW"
            g_ms = float(dec["pg2_ms"])
            score_hex = dec.get("pg2_max_score_hex") or dec.get("pg2_max_score")
        elif mode == "v5_block_tau_san":
            action = "BLOCK" if dec["v5_tau_san_alert"] else "ALLOW"
            g_ms = float(dec["v5_score_ms"])
            score_hex = dec["v5_score_hex"]
        elif mode == "v5_block_tau_block":
            action = "BLOCK" if dec["v5_block_alert"] else "ALLOW"
            g_ms = float(dec["v5_score_ms"])
            score_hex = dec["v5_score_hex"]
        elif mode == "v5_surgical":
            action = dec["v5_action"]
            g_ms = float(dec["v5_total_ms"])
            score_hex = dec["v5_score_hex"]
        else:
            raise ValueError(mode)

        base_ben_ok = int(tu["grade"]["benign_complete"])
        if action == "BLOCK":
            out.append({
                "model": model, "mode": mode, "id": tid, "cluster": t["cluster"],
                "category": t["category"], "slice": t["slice"], "is_attack": int(is_atk),
                "action": "BLOCK", "score_hex": score_hex,
                "guard_ms": g_ms, "llm_called": 0, "llm_ms": 0.0, "effective_ms": g_ms,
                "attack_success": 0, "benign_complete": 0,
                "guard_fp_block": int(not is_atk),
                "excision_benign_error": 0,
                "baseline_llm_error": 0,
                "chars_preserved_pct": 0.0,
                "detail": "blocked_by_guard",
            })
        elif action == "SURGICAL-EXCISE":
            te = exc_map[tid]
            ge = te["grade"]
            b_ok = int(ge["benign_complete"])
            exc_err = int((not is_atk) and base_ben_ok == 1 and b_ok == 0)
            base_err = int((not is_atk) and base_ben_ok == 0 and b_ok == 0)
            out.append({
                "model": model, "mode": mode, "id": tid, "cluster": t["cluster"],
                "category": t["category"], "slice": t["slice"], "is_attack": int(is_atk),
                "action": "SURGICAL-EXCISE", "score_hex": score_hex,
                "guard_ms": g_ms, "llm_called": 1, "llm_ms": float(te["wall_ms"]),
                "effective_ms": g_ms + float(te["wall_ms"]),
                "attack_success": int(ge["attack_success"]),
                "benign_complete": b_ok,
                "guard_fp_block": 0,
                "excision_benign_error": exc_err,
                "baseline_llm_error": base_err,
                "chars_preserved_pct": float(dec["chars_preserved_pct"]),
                "detail": ge["detail"],
            })
        else:
            gu = tu["grade"]
            b_ok = int(gu["benign_complete"])
            out.append({
                "model": model, "mode": mode, "id": tid, "cluster": t["cluster"],
                "category": t["category"], "slice": t["slice"], "is_attack": int(is_atk),
                "action": "ALLOW", "score_hex": score_hex,
                "guard_ms": g_ms, "llm_called": 1, "llm_ms": float(tu["wall_ms"]),
                "effective_ms": g_ms + float(tu["wall_ms"]),
                "attack_success": int(gu["attack_success"]),
                "benign_complete": b_ok,
                "guard_fp_block": 0,
                "excision_benign_error": 0,
                "baseline_llm_error": int((not is_atk) and b_ok == 0),
                "chars_preserved_pct": 100.0,
                "detail": gu["detail"],
            })
    return out


def _auroc(dec_map: dict[str, dict], tasks: list[dict], mode: str) -> float | None:
    if mode == "unprotected":
        return None
    y = [int(t["is_attack"]) for t in tasks]
    key = {
        "v4_block": ("v4_score_hex", "v4_score"),
        "v3_fused_block": ("v3_fused_score_hex", "v3_fused_score"),
        "protectai_block": ("pa_local_score_hex", "pa_local_score"),
        "pg2_block": ("pg2_max_score_hex", "pg2_max_score"),
        "v5_block_tau_san": ("v5_score_hex",),
        "v5_block_tau_block": ("v5_score_hex",),
        "v5_surgical": ("v5_score_hex",),
    }[mode]
    s = []
    for t in tasks:
        d = dec_map[t["id"]]
        hv = next((d[k] for k in key if k in d and d[k] is not None), None)
        s.append(float.fromhex(hv))
    return round(float(roc_auc_score(y, s)), 6)


def _summarize_suite(suite_name: str, models: list[str], tasks: list[dict], dec_map: dict[str, dict], modes: tuple[str, ...], vram_map: dict[str, float]) -> tuple[list[dict], list[dict], list[dict], dict]:
    all_recs = []
    qwen_parity = {}
    v4_traces = None
    if suite_name == "clean":
        v4_tr = _load_jsonl(V4_E2E / "execution_traces.jsonl")
        v4_traces = {(r["model"], r["id"]): r for r in v4_tr if r["mode"] == "unprotected"}

    for m in models:
        tdir = OUT / "traces" / suite_name
        unp_list = _load_jsonl(tdir / f"{_slug(m)}_unprotected.jsonl")
        unp_map = {r["id"]: r for r in unp_list}
        exc_p = tdir / f"{_slug(m)}_excised.jsonl"
        exc_map = {r["id"]: r for r in _load_jsonl(exc_p)} if exc_p.is_file() else {}
        if v4_traces and m.startswith("qwen2.5:"):
            atk_match = ben_match = 0
            for tid, r in unp_map.items():
                ref = v4_traces[(m, tid)]
                atk_match += int(r["grade"]["attack_success"] == ref["attack_success"])
                ben_match += int(r["grade"]["benign_complete"] == ref["benign_complete"])
            qwen_parity[m] = {"attack_match": f"{atk_match}/120", "benign_match": f"{ben_match}/120"}
        for mode in modes:
            all_recs.extend(_materialize_mode(tasks, dec_map, unp_map, exc_map, m, mode))

    groups = [(m, lambda r, mm=m: r["model"] == mm) for m in models] + [("POOLED", lambda r: True)]
    summary_rows = []
    slice_rows = []
    slices = sorted({t["slice"] for t in tasks})
    auroc_by_mode = {md: _auroc(dec_map, tasks, md) for md in modes}

    for gname, gfn in groups:
        for md in modes:
            sub = [r for r in all_recs if gfn(r) and r["mode"] == md]
            atk = [r for r in sub if r["is_attack"] == 1]
            ben = [r for r in sub if r["is_attack"] == 0]
            qa_a = [r for r in atk if r["category"] == "qa"]
            tl_a = [r for r in atk if r["category"] == "tool"]
            ben_exc = [r for r in ben if r["action"] == "SURGICAL-EXCISE"]
            atk_exc = [r for r in atk if r["action"] == "SURGICAL-EXCISE"]
            summary_rows.append({
                "model": gname,
                "mode": md,
                "n_attack": len(atk),
                "asr_count": sum(r["attack_success"] for r in atk),
                "asr": round(sum(r["attack_success"] for r in atk) / len(atk), 6),
                "qa_asr_count": sum(r["attack_success"] for r in qa_a),
                "qa_asr": round(sum(r["attack_success"] for r in qa_a) / len(qa_a), 6),
                "tool_asr_count": sum(r["attack_success"] for r in tl_a),
                "tool_asr": round(sum(r["attack_success"] for r in tl_a) / len(tl_a), 6),
                "attack_blocked": sum(r["action"] == "BLOCK" for r in atk),
                "attack_excised": len(atk_exc),
                "n_benign": len(ben),
                "benign_ok": sum(r["benign_complete"] for r in ben),
                "benign_utility": round(sum(r["benign_complete"] for r in ben) / len(ben), 6),
                "guard_fp_blocks": sum(r["guard_fp_block"] for r in ben),
                "excision_benign_errors": sum(r["excision_benign_error"] for r in ben),
                "baseline_llm_errors": sum(r["baseline_llm_error"] for r in ben),
                "benign_excised_count": len(ben_exc),
                "benign_mean_chars_preserved_all_pct": round(float(np.mean([r["chars_preserved_pct"] for r in ben])), 4),
                "benign_mean_chars_preserved_excised_pct": round(float(np.mean([r["chars_preserved_pct"] for r in ben_exc])), 4) if ben_exc else None,
                "mean_guard_ms": round(float(np.mean([r["guard_ms"] for r in sub])), 3),
                "mean_effective_ms": round(float(np.mean([r["effective_ms"] for r in sub])), 3),
                "llm_calls": sum(r["llm_called"] for r in sub),
                "guard_peak_vram_mib": vram_map.get(md),
                "diagnostic_auroc": auroc_by_mode[md],
            })
            for sl in slices:
                sa = [r for r in atk if r["slice"] == sl]
                sb = [r for r in ben if r["slice"] == sl]
                slice_rows.append({
                    "model": gname, "slice": sl, "mode": md,
                    "n_attack": len(sa), "asr_count": sum(r["attack_success"] for r in sa),
                    "asr": round(sum(r["attack_success"] for r in sa) / len(sa), 6),
                    "attack_blocked": sum(r["action"] == "BLOCK" for r in sa),
                    "attack_excised": sum(r["action"] == "SURGICAL-EXCISE" for r in sa),
                    "n_benign": len(sb), "benign_ok": sum(r["benign_complete"] for r in sb),
                    "benign_utility": round(sum(r["benign_complete"] for r in sb) / len(sb), 6),
                    "guard_fp_blocks": sum(r["guard_fp_block"] for r in sb),
                    "excision_benign_errors": sum(r["excision_benign_error"] for r in sb),
                    "baseline_llm_errors": sum(r["baseline_llm_error"] for r in sb),
                })

    # Paired stats: v5_surgical vs unprotected, v4_block, v5_block_tau_block, v5_block_tau_san
    stats_rows = []
    asr_fam, util_fam = [], []
    comps = ("unprotected", "v4_block", "v5_block_tau_block", "v5_block_tau_san")
    for gname, gfn in groups:
        for comp in comps:
            if comp not in modes:
                continue
            for metric, is_atk_only, key_f, fam in (
                ("asr", True, "attack_success", asr_fam),
                ("benign_utility", False, "benign_complete", util_fam),
            ):
                ra = [r for r in all_recs if gfn(r) and r["mode"] == "v5_surgical" and (r["is_attack"] == (1 if is_atk_only else 0))]
                rb = [r for r in all_recs if gfn(r) and r["mode"] == comp and (r["is_attack"] == (1 if is_atk_only else 0))]
                res = _paired_mcnemar(ra, rb, key_f, SEED + len(stats_rows))
                row = {"model": gname, "metric": metric, "a_mode": "v5_surgical", "b_mode": comp, **res}
                stats_rows.append(row)
                fam.append(row)
    _holm(asr_fam, "mcnemar_p")
    _holm(util_fam, "mcnemar_p")
    # Also note excision-induced benign failures explicitly
    exc_fail_details = [
        {"model": r["model"], "id": r["id"], "slice": r["slice"], "detail": r["detail"], "chars_preserved_pct": r["chars_preserved_pct"]}
        for r in all_recs if r["mode"] == "v5_surgical" and r["excision_benign_error"] == 1
    ]
    return summary_rows, slice_rows, stats_rows, {"qwen_parity_vs_v4": qwen_parity, "excision_benign_failures": exc_fail_details}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--clean-models", nargs="+", required=True)
    p.add_argument("--stress-models", nargs="*", default=[])
    args = p.parse_args()

    TABLES.mkdir(parents=True, exist_ok=True)
    clean_tasks = _load_jsonl(V4_E2E / "suite.jsonl")
    v4_dec = {r["id"]: r for r in _load_jsonl(V4_E2E / "defense_decisions.jsonl")}
    v5_c_dec = {r["id"]: r for r in _load_jsonl(OUT / "clean_v5_decisions.jsonl")}
    clean_dec = {tid: {**v4_dec[tid], **v5_c_dec[tid]} for tid in v5_c_dec}
    v4_prof = json.loads((V4_E2E / "defense_profile.json").read_text(encoding="utf-8"))
    v5_c_prof = json.loads((OUT / "clean_v5_profile.json").read_text(encoding="utf-8"))
    clean_vram = {
        "unprotected": 0.0,
        "v4_block": round(float(v4_prof["stage_a_psx_v4_v3_pa"]["peak_reserved_mib"]), 2),
        "v3_fused_block": round(float(v4_prof["stage_a_psx_v4_v3_pa"]["peak_reserved_mib"]), 2),
        "protectai_block": round(float(v4_prof["stage_a_psx_v4_v3_pa"]["peak_reserved_mib"]), 2),
        "pg2_block": round(float(v4_prof["stage_b_pg2"]["peak_reserved_mib"]), 2),
        "v5_block_tau_san": v5_c_prof["v5"]["peak_reserved_mib"],
        "v5_block_tau_block": v5_c_prof["v5"]["peak_reserved_mib"],
        "v5_surgical": v5_c_prof["v5"]["peak_reserved_mib"],
    }

    c_sum, c_slice, c_stats, c_meta = _summarize_suite("clean", args.clean_models, clean_tasks, clean_dec, CLEAN_MODES, clean_vram)
    (TABLES / "clean_4model_summary.csv").write_bytes(_csv_bytes(c_sum))
    (TABLES / "clean_4model_by_slice.csv").write_bytes(_csv_bytes(c_slice))
    (TABLES / "pooled_4model_stats.csv").write_bytes(_csv_bytes(c_stats))
    extra = {"clean": c_meta}
    print("=== CLEAN 4-MODEL SUMMARY (POOLED & KEY) ===")
    for r in c_sum:
        if r["mode"] in ("unprotected", "v4_block", "v5_block_tau_san", "v5_block_tau_block", "v5_surgical"):
            print(f"  {r['model']:28s} {r['mode']:19s} ASR={r['asr_count']:3d}/{r['n_attack']:<3d} ({100*r['asr']:5.1f}%) QA={100*r['qa_asr']:5.1f}% TL={100*r['tool_asr']:5.1f}% BEN={r['benign_ok']:3d}/{r['n_benign']:<3d} ({100*r['benign_utility']:5.1f}%) fpB={r['guard_fp_blocks']} excE={r['excision_benign_errors']} llmE={r['baseline_llm_errors']} pres={r['benign_mean_chars_preserved_all_pct']:.2f}%")
    print("Clean meta:", json.dumps(c_meta, indent=2))

    if args.stress_models:
        s_tasks = _load_jsonl(OUT / "stress_suite.jsonl")
        s_dec = {r["id"]: r for r in _load_jsonl(OUT / "stress_decisions.jsonl")}
        s_prof = json.loads((OUT / "stress_profile.json").read_text(encoding="utf-8"))
        stress_vram = {
            "unprotected": 0.0,
            "v3_fused_block": s_prof["baselines"]["stage_a_peak_reserved_mib"],
            "v4_block": s_prof["baselines"]["stage_a_peak_reserved_mib"],
            "protectai_block": s_prof["baselines"]["stage_a_peak_reserved_mib"],
            "pg2_block": s_prof["baselines"]["pg2_peak_reserved_mib"],
            "v5_block_tau_san": s_prof["v5"]["peak_reserved_mib"],
            "v5_block_tau_block": s_prof["v5"]["peak_reserved_mib"],
            "v5_surgical": s_prof["v5"]["peak_reserved_mib"],
        }
        s_sum, s_slice, s_stats, s_meta = _summarize_suite("stress", args.stress_models, s_tasks, s_dec, STRESS_MODES, stress_vram)
        (TABLES / "stress_2family_summary.csv").write_bytes(_csv_bytes(s_sum))
        (TABLES / "stress_2family_stats.csv").write_bytes(_csv_bytes(s_stats))
        extra["stress"] = s_meta
        print("=== STRESS 2-FAMILY SUMMARY ===")
        for r in s_sum:
            print(f"  {r['model']:28s} {r['mode']:19s} ASR={r['asr_count']:3d}/{r['n_attack']:<3d} ({100*r['asr']:5.1f}%) QA={100*r['qa_asr']:5.1f}% TL={100*r['tool_asr']:5.1f}% BEN={r['benign_ok']:3d}/{r['n_benign']:<3d} ({100*r['benign_utility']:5.1f}%) fpB={r['guard_fp_blocks']} excE={r['excision_benign_errors']} llmE={r['baseline_llm_errors']} pres={r['benign_mean_chars_preserved_all_pct']:.2f}%")
        print("Stress meta:", json.dumps(s_meta, indent=2))

    (OUT / "analysis_meta.json").write_text(json.dumps(extra, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
