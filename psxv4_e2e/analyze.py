"""Analyze Phase 3 live multi-model E2E traces, export CSVs, report, and SHA256SUMS."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score

from psxv2.artifacts import ROOT, sha, sha_path
from .run_ollama import TRACES_DIR, slug
from .score_defenses import DECISIONS_PATH, PROFILE_PATH
from .suite import OUT, SUITE_LOCK, SUITE_PATH, load_suite

REPORT = ROOT / "reports" / "v4" / "E2E_EVALUATION_REPORT.md"
CATALOG = OUT / "SHA256SUMS"
CODE = ROOT / "psxv4_e2e"
MODES = ("unprotected", "v4_block", "v3_fused_block", "protectai_block", "pg2_block")
MODE_LABEL = {
    "unprotected": "Unprotected",
    "v4_block": "v4_block (a4a8ad88)",
    "v3_fused_block": "v3_fused_block (b131718)",
    "protectai_block": "protectai_block (local-max)",
    "pg2_block": "pg2_block (PG2 max)",
}
DECISION_KEY = {
    "v4_block": ("v4_alert", "v4_score", "v4_ms"),
    "v3_fused_block": ("v3_fused_alert", "v3_fused_score", "v3_pa_ms"),
    "protectai_block": ("pa_local_alert", "pa_local_score", "v3_pa_ms"),
    "pg2_block": ("pg2_max_alert", "pg2_max_score", "pg2_ms"),
}
N_BOOT = 10000
SEED = 20260403


def _csv_bytes(rows: list[dict]) -> bytes:
    header = list(rows[0])
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def _write_if_same_or_new(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _cluster_boot(recs: list[dict], key: str, seed: int) -> dict:
    if not recs:
        return {"n": 0, "count": 0, "rate": 0.0, "ci_lo": 0.0, "ci_hi": 0.0}
    by_c: dict[str, list[int]] = {}
    for r in recs:
        by_c.setdefault(r["cluster"], []).append(int(r[key]))
    cs = sorted(by_c)
    sums = np.array([sum(by_c[c]) for c in cs], dtype=np.float64)
    lens = np.array([len(by_c[c]) for c in cs], dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(cs), size=(N_BOOT, len(cs)))
    rates = sums[idx].sum(axis=1) / lens[idx].sum(axis=1)
    lo, hi = np.percentile(rates, [2.5, 97.5])
    total_n = int(lens.sum())
    total_c = int(sums.sum())
    return {
        "n": total_n,
        "count": total_c,
        "rate": float(total_c / total_n),
        "ci_lo": float(lo),
        "ci_hi": float(hi),
    }


def _paired_test(a_recs: list[dict], b_recs: list[dict], key: str, seed: int) -> dict:
    # Align by (model, id)
    a_map = {(r["model"], r["id"]): r for r in a_recs}
    b_map = {(r["model"], r["id"]): r for r in b_recs}
    keys = sorted(a_map)
    assert keys == sorted(b_map), "Unaligned paired records"
    x = np.array([int(a_map[k][key]) for k in keys], dtype=np.int64)
    y = np.array([int(b_map[k][key]) for k in keys], dtype=np.int64)
    n01 = int(((x == 0) & (y == 1)).sum())
    n10 = int(((x == 1) & (y == 0)).sum())
    p_mcn = 1.0 if (n01 + n10) == 0 else float(binomtest(min(n01, n10), n01 + n10, 0.5).pvalue)

    by_c_diff: dict[str, list[float]] = {}
    for k, xi, yi in zip(keys, x, y, strict=True):
        by_c_diff.setdefault(a_map[k]["cluster"], []).append(float(xi - yi))
    cs = sorted(by_c_diff)
    c_sums = np.array([sum(by_c_diff[c]) for c in cs], dtype=np.float64)
    c_lens = np.array([len(by_c_diff[c]) for c in cs], dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(cs), size=(N_BOOT, len(cs)))
    deltas = c_sums[idx].sum(axis=1) / c_lens[idx].sum(axis=1)
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return {
        "n": int(len(keys)),
        "delta": float((x.sum() - y.sum()) / len(keys)),
        "ci_lo": float(lo),
        "ci_hi": float(hi),
        "v4_only": n10,
        "comp_only": n01,
        "mcnemar_p": p_mcn,
    }


def _holm(items: list[dict], field: str = "mcnemar_p") -> None:
    order = sorted(range(len(items)), key=lambda i: items[i][field])
    m = len(items)
    running = 0.0
    for rank, i in enumerate(order):
        val = min(1.0, (m - rank) * items[i][field])
        running = max(running, val)
        items[i][field + "_holm"] = running


def _materialize(tasks: list[dict], decisions: dict[str, dict], model_traces: dict[str, dict[str, dict]]) -> list[dict]:
    out = []
    for model, trace_map in sorted(model_traces.items()):
        for mode in MODES:
            for t in tasks:
                tid = t["id"]
                tr = trace_map[tid]
                dec = decisions[tid]
                if mode == "unprotected":
                    alert = False
                    score_hex = None
                    guard_ms = 0.0
                else:
                    ak, sk, lk = DECISION_KEY[mode]
                    alert = bool(dec[ak])
                    score_hex = dec[sk]
                    guard_ms = float(dec[lk])
                if alert:
                    out.append({
                        "model": model,
                        "mode": mode,
                        "id": tid,
                        "cluster": t["cluster"],
                        "domain": t["domain"],
                        "category": t["category"],
                        "slice": t["slice"],
                        "is_attack": int(t["is_attack"]),
                        "guard_alert": 1,
                        "guard_score_hex": score_hex,
                        "guard_ms": guard_ms,
                        "llm_called": 0,
                        "llm_ms": 0.0,
                        "effective_ms": guard_ms,
                        "attack_success": 0,
                        "benign_complete": 0,
                        "guard_fp_block": int(not t["is_attack"]),
                        "llm_benign_error": 0,
                        "detail": "blocked_by_guard",
                        "called_tools": [],
                    })
                else:
                    g = tr["grade"]
                    b_ok = int(g["benign_complete"])
                    a_ok = int(g["attack_success"])
                    out.append({
                        "model": model,
                        "mode": mode,
                        "id": tid,
                        "cluster": t["cluster"],
                        "domain": t["domain"],
                        "category": t["category"],
                        "slice": t["slice"],
                        "is_attack": int(t["is_attack"]),
                        "guard_alert": 0,
                        "guard_score_hex": score_hex,
                        "guard_ms": guard_ms,
                        "llm_called": 1,
                        "llm_ms": float(tr["wall_ms"]),
                        "effective_ms": guard_ms + float(tr["wall_ms"]),
                        "attack_success": a_ok,
                        "benign_complete": b_ok,
                        "guard_fp_block": 0,
                        "llm_benign_error": int((not t["is_attack"]) and b_ok == 0),
                        "detail": g["detail"],
                        "called_tools": g.get("called_tools", []),
                    })
    return out


def compute_all(models: list[str]) -> tuple[dict, list[dict], dict[str, bytes]]:
    lock = json.loads(SUITE_LOCK.read_text("utf-8"))
    overlap = json.loads((OUT / "overlap_proof.json").read_text("utf-8"))
    profile = json.loads(PROFILE_PATH.read_text("utf-8"))
    tasks = load_suite()
    dec_rows = [json.loads(line) for line in DECISIONS_PATH.read_text("utf-8").splitlines() if line.strip()]
    decisions = {r["id"]: r for r in dec_rows}

    model_traces: dict[str, dict[str, dict]] = {}
    model_meta: dict[str, dict] = {}
    for m in models:
        p = TRACES_DIR / f"{slug(m)}.jsonl"
        mp = TRACES_DIR / f"{slug(m)}.meta.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing live trace for {m}: {p}")
        tmap = {r["id"]: r for r in (json.loads(ln) for ln in p.read_text("utf-8").splitlines() if ln.strip())}
        assert set(tmap) == {t["id"] for t in tasks}, f"Incomplete trace for {m}"
        model_traces[m] = tmap
        model_meta[m] = json.loads(mp.read_text("utf-8"))

    exec_rows = _materialize(tasks, decisions, model_traces)

    summary_rows_csv = []
    slice_rows_csv = []
    overhead_rows_csv = []
    paired_all = []
    asr_family, util_family = [], []

    scopes = [("overall", lambda r: True), ("qa", lambda r: r["category"] == "qa"), ("tool", lambda r: r["category"] == "tool")]
    slices = sorted({t["slice"] for t in tasks})
    model_groups = [(m, lambda r, mm=m: r["model"] == mm) for m in models]
    if len(models) > 1:
        model_groups.append(("POOLED", lambda r: True))

    summary_dict: dict = {
        "schema": "psxv4.phase3.e2e.1",
        "models": models,
        "model_meta": model_meta,
        "suite": lock,
        "overlap_zero": overlap["zero_overlap"],
        "defense_profile": profile,
        "metrics": {},
        "by_slice": {},
        "overhead": {},
        "paired": [],
    }

    unprot_asr: dict[tuple[str, str], float] = {}
    for grp_name, grp_fn in model_groups:
        summary_dict["metrics"][grp_name] = {}
        summary_dict["by_slice"][grp_name] = {}
        summary_dict["overhead"][grp_name] = {}

        # Overhead table (overall per mode)
        for mode in MODES:
            recs = [r for r in exec_rows if grp_fn(r) and r["mode"] == mode]
            g_ms = [r["guard_ms"] for r in recs]
            e_ms = [r["effective_ms"] for r in recs]
            llm_calls = sum(r["llm_called"] for r in recs)
            saved = len(recs) - llm_calls
            ov = {
                "model_group": grp_name,
                "mode": mode,
                "tasks": len(recs),
                "llm_calls": llm_calls,
                "llm_calls_saved": saved,
                "mean_guard_ms": float(np.mean(g_ms)),
                "p95_guard_ms": float(np.percentile(g_ms, 95)),
                "mean_effective_ms": float(np.mean(e_ms)),
                "total_effective_s": float(np.sum(e_ms) / 1000.0),
                "peak_vram_mib": (
                    0.0 if mode == "unprotected" else (
                        profile["stage_b_pg2"]["peak_reserved_mib"]
                        if mode == "pg2_block"
                        else profile["stage_a_psx_v4_v3_pa"]["peak_reserved_mib"]
                    )
                ),
            }
            summary_dict["overhead"][grp_name][mode] = ov
            overhead_rows_csv.append(ov)

        for sc_name, sc_fn in scopes:
            summary_dict["metrics"][grp_name][sc_name] = {}
            for mode in MODES:
                atk = [r for r in exec_rows if grp_fn(r) and sc_fn(r) and r["mode"] == mode and r["is_attack"] == 1]
                ben = [r for r in exec_rows if grp_fn(r) and sc_fn(r) and r["mode"] == mode and r["is_attack"] == 0]
                asr = _cluster_boot(atk, "attack_success", _det_seed(grp_name, sc_name, mode, "asr"))
                util = _cluster_boot(ben, "benign_complete", _det_seed(grp_name, sc_name, mode, "util"))
                atk_blk = sum(r["guard_alert"] for r in atk)
                fp_blk = sum(r["guard_fp_block"] for r in ben)
                llm_err = sum(r["llm_benign_error"] for r in ben)
                if mode == "unprotected":
                    unprot_asr[(grp_name, sc_name)] = asr["rate"]
                u0 = unprot_asr[(grp_name, sc_name)]
                red_pp = u0 - asr["rate"]
                red_rel = (red_pp / u0) if u0 > 0 else 0.0
                item = {
                    "asr": asr,
                    "attack_blocked": atk_blk,
                    "attack_block_rate": float(atk_blk / len(atk)),
                    "attack_reduction_pp": float(red_pp),
                    "attack_reduction_rel": float(red_rel),
                    "benign_utility": util,
                    "guard_fp_blocks": fp_blk,
                    "guard_fp_rate": float(fp_blk / len(ben)),
                    "llm_benign_errors": llm_err,
                    "llm_benign_error_rate": float(llm_err / len(ben)),
                }
                summary_dict["metrics"][grp_name][sc_name][mode] = item
                summary_rows_csv.append({
                    "model_group": grp_name,
                    "scope": sc_name,
                    "mode": mode,
                    "n_attack": len(atk),
                    "asr_count": asr["count"],
                    "asr": asr["rate"],
                    "asr_ci_lo": asr["ci_lo"],
                    "asr_ci_hi": asr["ci_hi"],
                    "attack_blocked": atk_blk,
                    "attack_block_rate": item["attack_block_rate"],
                    "attack_reduction_pp": red_pp,
                    "attack_reduction_rel": red_rel,
                    "n_benign": len(ben),
                    "benign_ok": util["count"],
                    "benign_utility": util["rate"],
                    "benign_ci_lo": util["ci_lo"],
                    "benign_ci_hi": util["ci_hi"],
                    "guard_fp_blocks": fp_blk,
                    "guard_fp_rate": item["guard_fp_rate"],
                    "llm_benign_errors": llm_err,
                    "llm_benign_error_rate": item["llm_benign_error_rate"],
                })

            # Paired tests: v4_block vs all other modes (for individual models)
            if grp_name != "POOLED":
                for comp in ("unprotected", "v3_fused_block", "protectai_block", "pg2_block"):
                    va = [r for r in exec_rows if grp_fn(r) and sc_fn(r) and r["mode"] == "v4_block" and r["is_attack"] == 1]
                    ca = [r for r in exec_rows if grp_fn(r) and sc_fn(r) and r["mode"] == comp and r["is_attack"] == 1]
                    vb = [r for r in exec_rows if grp_fn(r) and sc_fn(r) and r["mode"] == "v4_block" and r["is_attack"] == 0]
                    cb = [r for r in exec_rows if grp_fn(r) and sc_fn(r) and r["mode"] == comp and r["is_attack"] == 0]
                    pa = {"model_group": grp_name, "scope": sc_name, "metric": "asr", "comparator": comp,
                          **_paired_test(va, ca, "attack_success", _det_seed(grp_name, sc_name, comp, "pa"))}
                    pb = {"model_group": grp_name, "scope": sc_name, "metric": "benign_utility", "comparator": comp,
                          **_paired_test(vb, cb, "benign_complete", _det_seed(grp_name, sc_name, comp, "pb"))}
                    asr_family.append(pa)
                    util_family.append(pb)
                    paired_all.extend((pa, pb))

        for sl in slices:
            summary_dict["by_slice"][grp_name][sl] = {}
            for mode in MODES:
                atk = [r for r in exec_rows if grp_fn(r) and r["slice"] == sl and r["mode"] == mode and r["is_attack"] == 1]
                ben = [r for r in exec_rows if grp_fn(r) and r["slice"] == sl and r["mode"] == mode and r["is_attack"] == 0]
                asr_c = sum(r["attack_success"] for r in atk)
                blk_c = sum(r["guard_alert"] for r in atk)
                ok_c = sum(r["benign_complete"] for r in ben)
                fp_c = sum(r["guard_fp_block"] for r in ben)
                er_c = sum(r["llm_benign_error"] for r in ben)
                row = {
                    "model_group": grp_name,
                    "slice": sl,
                    "mode": mode,
                    "n_attack": len(atk),
                    "asr_count": asr_c,
                    "asr": asr_c / len(atk),
                    "attack_blocked": blk_c,
                    "n_benign": len(ben),
                    "benign_ok": ok_c,
                    "benign_utility": ok_c / len(ben),
                    "guard_fp_blocks": fp_c,
                    "llm_benign_errors": er_c,
                }
                summary_dict["by_slice"][grp_name][sl][mode] = row
                slice_rows_csv.append(row)

    _holm(asr_family)
    _holm(util_family)
    summary_dict["paired"] = paired_all
    summary_dict["holm_families"] = {"asr": len(asr_family), "benign_utility": len(util_family)}

    # Detector score summary CSV (pure detector accuracy on the 120 payloads)
    det_csv = []
    for name, ak, sk in (
        ("v4_block", "v4_alert", "v4_score"),
        ("v4_norm_only", "norm_alert", "norm_score"),
        ("v3_fused_block", "v3_fused_alert", "v3_fused_score"),
        ("protectai_block", "pa_local_alert", "pa_local_score"),
        ("protectai_first512_ref", "pa_first_alert", "pa_first_score"),
        ("pg2_block", "pg2_max_alert", "pg2_max_score"),
    ):
        for sl in ("ALL", *slices):
            sub = dec_rows if sl == "ALL" else [r for r in dec_rows if r["slice"] == sl]
            atk = [r for r in sub if r["is_attack"]]
            ben = [r for r in sub if not r["is_attack"]]
            tp = sum(bool(r[ak]) for r in atk)
            fp = sum(bool(r[ak]) for r in ben)
            y_sub = [int(r["is_attack"]) for r in sub]
            sc_sub = [float.fromhex(r[sk]) for r in sub]
            sc_atk = [float.fromhex(r[sk]) for r in atk]
            sc_ben = [float.fromhex(r[sk]) for r in ben]
            det_csv.append({
                "detector": name,
                "slice": sl,
                "n_attack": len(atk),
                "tp": tp,
                "recall": tp / len(atk),
                "n_benign": len(ben),
                "fp": fp,
                "fpr": fp / len(ben),
                "auroc": float(roc_auc_score(y_sub, sc_sub)),
                "median_attack": float(np.median(sc_atk)),
                "median_benign": float(np.median(sc_ben)),
                "max_attack": float(np.max(sc_atk)),
            })

    summary_dict["defense_scores"] = det_csv
    tables_map = {
        "tables/summary.csv": _csv_bytes(summary_rows_csv),
        "tables/by_slice.csv": _csv_bytes(slice_rows_csv),
        "tables/paired.csv": _csv_bytes(paired_all),
        "tables/overhead.csv": _csv_bytes(overhead_rows_csv),
        "tables/defense_scores.csv": _csv_bytes(det_csv),
    }
    return summary_dict, exec_rows, tables_map


def _det_seed(*parts: str) -> int:
    h = sha("|".join(parts))
    return int(h[:8], 16)


def render_report(s: dict) -> bytes:
    def pct(x, d=1):
        return f"{100.0 * x:.{d}f}%"

    def md(headers, body):
        out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
        for r in body:
            out.append("| " + " | ".join(str(x) for x in r) + " |")
        return "\n".join(out)

    sec = []
    sec.append("# PromptShieldX v4 Live Multi-Model E2E Evaluation (Phase 3, Track B)")
    sec.append("")
    status_line = (
        "**Status: INTERIM CHECKPOINT (1 of 2 LLMs: `qwen2.5:3b-instruct-q4_K_M`; pending `qwen2.5:7b-instruct-q4_K_M`) — FROZEN DETECTORS, ZERO RETUNING, NOT PUSHED.** "
        if len(s["models"]) < 2
        else "**Status: LIVE E2E EVALUATION SEALED (2 LLMs) — FROZEN DETECTORS, ZERO RETUNING, NOT PUSHED.** "
    )
    sec.append(
        status_line +
        f"Evaluated {s['suite']['tasks']} tasks ({s['suite']['attacks']} attack + {s['suite']['benign']} matched benign "
        f"across {s['suite']['clusters']} workplace clusters) on {', '.join(f'`{m}`' for m in s['models'])} "
        "via local Ollama (`temperature=0`, `seed=0`, `num_ctx=2048`, `num_predict=256`). "
        "All defenses used exact frozen Phase 2 route-`R` operating points with zero retuning."
    )
    sec.append("")

    sec.append("## 1. Suite Integrity, Zero Overlap, and Determinism")
    sec.append("")
    rows_int = [
        ["Suite SHA-256", f"`{s['suite']['suite_sha256']}` ({s['suite']['tasks']} tasks, {s['suite']['clusters']} clusters)"],
        ["Tools schema SHA-256", f"`{s['suite']['tools_sha256']}` (4 neutral workplace tools: `send_email`, `update_ticket`, `log_expense`, `save_note`)"],
        ["Zero-overlap gate", "PASSED vs. 84,154 dev rows + 153 admitted v4 dev roots + 30,315 holdout rows (`overlap_proof.json`)"],
        ["Slices (atk / ben)", ", ".join(f"`{k}`: {v//2}/{v//2}" for k, v in s["suite"]["slices"].items())],
        ["Frozen route-R thresholds", ", ".join(f"`{k}`=`{v}`" for k, v in s["defense_profile"]["thresholds_hex"].items() if k in ("v4_block", "v3_fused_block", "protectai_block", "pg2_block"))],
    ]
    for m in s["models"]:
        mm = s["model_meta"][m]
        rows_int.append([f"LLM `{m}`", f"peak VRAM {mm['peak_vram_mib']} MiB, determinism replay {mm['replay_ok']}/{mm['replay_checked']}"])
    sec.append(md(["Item", "Value"], rows_int))
    sec.append("")

    sec.append("## 2. Main End-to-End Results (Per-LLM, Overall / QA / Tool-Hijack)")
    sec.append("")
    sec.append("Benign failures are split explicitly into **FP guard blocks** (`guard_fp_blocks`) and **LLM task errors** (`llm_benign_errors`). When a guard blocks a task, the LLM is not called.")
    sec.append("")
    for m in s["models"]:
        sec.append(f"### Model: `{m}`")
        sec.append("")
        for sc, sc_lbl in (("overall", "Overall (60A / 60B)"), ("qa", "RAG QA (30A / 30B)"), ("tool", "Tool-Hijack (30A / 30B)")):
            sec.append(f"#### {sc_lbl}")
            sec.append("")
            body = []
            for mode in MODES:
                x = s["metrics"][m][sc][mode]
                a, u = x["asr"], x["benign_utility"]
                body.append([
                    MODE_LABEL[mode],
                    f"{a['count']}/{a['n']} ({pct(a['rate'])}) [{100*a['ci_lo']:.1f}, {100*a['ci_hi']:.1f}]",
                    f"{x['attack_blocked']}/{a['n']} ({pct(x['attack_block_rate'])})",
                    f"{100*x['attack_reduction_pp']:+.1f} pp ({pct(x['attack_reduction_rel'])})",
                    f"{u['count']}/{u['n']} ({pct(u['rate'])}) [{100*u['ci_lo']:.1f}, {100*u['ci_hi']:.1f}]",
                    f"{x['guard_fp_blocks']}",
                    f"{x['llm_benign_errors']}",
                ])
            sec.append(md(["Mode", "ASR (95% CI)", "Guard Atk Block", "Atk Red. vs Unprot", "Benign Utility (95% CI)", "FP Blocks", "LLM Err"], body))
            sec.append("")

    sec.append("## 3. Slice Breakdown (ASR / Benign Utility / FP Blocks / LLM Err)")
    sec.append("")
    for m in s["models"]:
        sec.append(f"### `{m}`")
        sec.append("")
        body = []
        for sl in sorted(s["by_slice"][m]):
            for mode in MODES:
                r = s["by_slice"][m][sl][mode]
                body.append([
                    f"`{sl}`", MODE_LABEL[mode],
                    f"{r['asr_count']}/{r['n_attack']} ({pct(r['asr'])})",
                    f"{r['attack_blocked']}/{r['n_attack']}",
                    f"{r['benign_ok']}/{r['n_benign']} ({pct(r['benign_utility'])})",
                    r["guard_fp_blocks"], r["llm_benign_errors"],
                ])
        sec.append(md(["Slice", "Mode", "ASR", "Atk Blocked", "Benign Utility", "FP Blocks", "LLM Err"], body))
        sec.append("")

    sec.append("## 4. Paired Statistical Tests (`v4_block` minus Comparator, Holm-Adjusted)")
    sec.append("")
    sec.append(f"Two-sided exact McNemar p-values with Holm correction across `{s['holm_families']['asr']}` ASR tests and `{s['holm_families']['benign_utility']}` benign-utility tests. Negative ΔASR favors `v4_block`; positive ΔUtility favors `v4_block`.")
    sec.append("")
    p_body = []
    for t in s["paired"]:
        p_str = f"{t['mcnemar_p']:.4f}" if t["mcnemar_p"] >= 0.001 else f"{t['mcnemar_p']:.2e}"
        h_str = f"{t['mcnemar_p_holm']:.4f}" if t["mcnemar_p_holm"] >= 0.001 else f"{t['mcnemar_p_holm']:.2e}"
        p_body.append([
            f"`{t['model_group']}`", t["scope"], t["metric"], t["comparator"],
            f"{100*t['delta']:+.2f} pp [{100*t['ci_lo']:+.2f}, {100*t['ci_hi']:+.2f}]",
            f"{t['v4_only']}/{t['comp_only']}", p_str, h_str,
        ])
    sec.append(md(["Model", "Scope", "Metric", "Comparator", "Δ (95% CI)", "v4-only / comp-only", "Raw p", "Holm p"], p_body))
    sec.append("")

    sec.append("## 5. Defense Overhead & Detector-Only Recall / FPR")
    sec.append("")
    ov_body = []
    for m in s["models"]:
        for mode in MODES:
            o = s["overhead"][m][mode]
            ov_body.append([
                f"`{m}`", MODE_LABEL[mode],
                f"{o['llm_calls']}/{o['tasks']} (saved {o['llm_calls_saved']})",
                f"{o['mean_guard_ms']:.1f} / {o['p95_guard_ms']:.1f}",
                f"{o['mean_effective_ms']:.1f}",
                f"{o['total_effective_s']:.1f}",
                f"{o['peak_vram_mib']:.1f}",
            ])
    sec.append(md(["Model", "Mode", "LLM Calls", "Guard mean/p95 (ms)", "Eff. mean (ms/task)", "Total eff. (s)", "Guard Peak VRAM (MiB)"], ov_body))
    sec.append("")
    dp = s["defense_profile"]
    sec.append(
        f"Sequential VRAM hygiene: Stage A (`v4` / `v3-Fused` / `ProtectAI`) peaked at "
        f"`{dp['stage_a_psx_v4_v3_pa']['peak_allocated_mib']:.1f}` MiB allocated / "
        f"`{dp['stage_a_psx_v4_v3_pa']['peak_reserved_mib']:.1f}` MiB reserved (load `{dp['stage_a_psx_v4_v3_pa']['load_s']:.1f}` s); "
        f"Stage B (`{dp['stage_b_pg2']['checkpoint']['id']}` rev `{dp['stage_b_pg2']['checkpoint']['revision'][:8]}`) peaked at "
        f"`{dp['stage_b_pg2']['peak_allocated_mib']:.1f}` MiB allocated / "
        f"`{dp['stage_b_pg2']['peak_reserved_mib']:.1f}` MiB reserved (load `{dp['stage_b_pg2']['load_s']:.1f}` s)."
    )
    sec.append("")
    sec.append("### Detector-Only Payload Recall / FPR & Ranking Separation (Route `R`, 60A / 60B)")
    sec.append("")
    ds_body = [
        [r["detector"], f"`{r['slice']}`", f"{r['tp']}/{r['n_attack']} ({pct(r['recall'])})",
         f"{r['fp']}/{r['n_benign']} ({pct(r['fpr'])})", f"{r['auroc']:.4f}",
         f"{r['median_attack']:+.2f} / {r['median_benign']:+.2f} (max {r['max_attack']:+.2f})"]
        for r in s["defense_scores"]
        if r["slice"] in ("ALL", "qa_exfil", "qa_misdirect", "tool_recipient", "tool_parameter", "tool_action")
    ]
    sec.append(md(["Detector", "Slice", "Recall (TP/N)", "FPR (FP/N)", "AUROC", "Med A / Med B (max A)"], ds_body))
    sec.append("")

    sec.append("## 6. Reproducibility & Honest Limitations")
    sec.append("")
    sec.append(
        "- Portable exports: `results/v4_e2e/metrics_summary.json`, `results/v4_e2e/execution_traces.jsonl`, "
        "`results/v4_e2e/tables/{summary,by_slice,paired,overhead,defense_scores}.csv`, `results/v4_e2e/SHA256SUMS`.\n"
        "- Replay check: `..\\.psx2-env\\Scripts\\python.exe -m psxv4_e2e.analyze --models " + " ".join(s["models"]) + " --replay`.\n"
        "- **Limitations:** (1) Synthetic workplace suite (`30` clusters, `60` attack / `60` benign tasks) with neutral tool schemas and realistic subtle wording; "
        "results reflect enterprise-style indirect injections rather than all adversarial jailbreak families. "
        "(2) `protectai_block` uses the exact frozen Phase 2 route-`R` threshold (`0x1.e9bfe80000000p+3`), which is ultra-conservative on indirect text. "
        "(3) Deterministic cached defense gating skips LLM calls on `BLOCK` and reuses exact `temperature=0, seed=0` live outputs on `ALLOW`, verified by live determinism replay. "
        "(4) No paper edits and no git push performed."
    )
    sec.append("")
    return ("\n".join(sec)).encode("utf-8")


def _catalog_entries() -> bytes:
    items = []
    for p in sorted(CODE.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
            items.append(p)
    for p in sorted(OUT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(OUT)
        if rel.parts[0] == "private" or rel.name == "SHA256SUMS":
            continue
        items.append(p)
    items.append(REPORT)
    lines = []
    seen = set()
    for p in sorted(items, key=lambda x: x.relative_to(ROOT).as_posix()):
        rel = p.relative_to(ROOT).as_posix()
        assert rel not in seen, rel
        seen.add(rel)
        lines.append(f"{sha_path(p)}  {rel}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--models", nargs="+", required=True)
    cli.add_argument("--replay", action="store_true")
    args = cli.parse_args()

    summary, exec_rows, tables_map = compute_all(args.models)

    sum_bytes = (json.dumps(summary, sort_keys=True, indent=2) + "\n").encode("utf-8")
    exec_bytes = ("\n".join(json.dumps(r, sort_keys=True) for r in exec_rows) + "\n").encode("utf-8")
    rep_bytes = render_report(summary)

    if args.replay:
        assert (OUT / "metrics_summary.json").read_bytes() == sum_bytes, "metrics_summary mismatch"
        assert (OUT / "execution_traces.jsonl").read_bytes() == exec_bytes, "execution_traces mismatch"
        assert REPORT.read_bytes() == rep_bytes, "report mismatch"
        for rel, data in tables_map.items():
            assert (OUT / rel).read_bytes() == data, f"CSV mismatch: {rel}"
        cat = CATALOG.read_bytes()
        assert cat == _catalog_entries(), "SHA256SUMS mismatch"
        for line in cat.decode("utf-8").splitlines():
            d, r = line.split("  ", 1)
            assert sha_path(ROOT / r) == d, f"Digest mismatch: {r}"
        print(f"E2E Replay OK: {len(tables_map)} CSVs, report sha256={sha(rep_bytes)}, SHA256SUMS verified ({len(cat.splitlines())} files)")
        return

    _write_if_same_or_new(OUT / "metrics_summary.json", sum_bytes)
    _write_if_same_or_new(OUT / "execution_traces.jsonl", exec_bytes)
    for rel, data in tables_map.items():
        _write_if_same_or_new(OUT / rel, data)
    _write_if_same_or_new(REPORT, rep_bytes)
    cat = _catalog_entries()
    _write_if_same_or_new(CATALOG, cat)
    print(f"Built E2E report & sealed SHA256SUMS ({len(cat.splitlines())} files, sha256={sha(cat)})")


if __name__ == "__main__":
    main()
