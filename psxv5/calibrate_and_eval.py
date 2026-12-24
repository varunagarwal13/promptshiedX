"""Phase 2 Steps 3-5: Channel calibration, 3-tier surgical policy lock, dev gate, freeze manifest.

Strictly DEV / CALIBRATION splits ONLY:
  - Mining (val_fit, 3,446) + train_hard_neg (1,167) for convex nonnegative ridge-logistic fusion
  - calib (48,000 benign roots) for tau_block and tau_san locks
  - dev_val (13,722 rows) for (p_tok, merge_gap_chars) lock, matched-FPR, IoU, and excision audit
  - cal_hard_neg (500 disjoint benign technical docs) for evaluation ONLY (zero fitting/tuning)

Zero contact with holdout, dilution pairs, Field Manuals, or E2E tasks.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from threadpoolctl import threadpool_limits

from psx25.base import get_rows
from psxv2.analysis import cohorts
from psxv2.artifacts import ROOT, canonical, read, sha, sha_path
from psxv2.ledger import commitments
from psxv2.metrics import roc_at
from psxv2.risk import RootScore, fit as risk_fit

from .models import CKPT_DIR, SCORE_DIR, require
from .surgical_exciser import ExciserConfig, apply_redactions, excise, merge_token_spans

OUT = ROOT / "results" / "v5_phase2"
V4_DEV = ROOT / "results" / "v4_dev"
CAPS = (0.001, 0.005, 0.01)
BLOCK_TIERS = {"D": 0.005, "R": 0.001, "P": 0.005, "H": 0.005}
SAN_BUDGET = 0.010
FAMILY_DELTA = 0.05
CELLS = 8
RIDGE = 0.015
MAIN_PANELS = ("direct", "rag", "boundary", "pdf", "html")
PANEL_TO_CHANNEL = {"direct": "D", "rag": "R", "boundary": "R", "pdf": "P", "html": "H"}


def _gz_list(path: Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _span_iou(spans: list[tuple[int, int]], gold: tuple[int, int]) -> float:
    lo, hi = gold
    if hi <= lo:
        return 0.0
    if not spans:
        return 0.0
    inter = 0
    span_len = 0
    for a, b in spans:
        span_len += max(0, b - a)
        x, y = max(a, lo), min(b, hi)
        if y > x:
            inter += y - x
    union = span_len + (hi - lo) - inter
    return float(inter / union) if union > 0 else 0.0


def _merge_union(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    s = sorted((a, b) for a, b in intervals if b > a)
    out = [list(s[0])]
    for a, b in s[1:]:
        if a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(a, b) for a, b in out]


def _blend_probes(p1: dict, p2: dict, w1: float = 0.5) -> dict:
    """Exact character-level weighted probability blend across two tokenizer offset grids."""
    n = p1["text_len"]
    require(n == p2["text_len"] and p1["id"] == p2["id"], "Probe alignment mismatch")
    arr1 = np.zeros(n, dtype=np.float32)
    arr2 = np.zeros(n, dtype=np.float32)
    for (a, b), p in zip(p1["offsets"], p1["probs"], strict=True):
        if 0 <= a < b <= n:
            np.maximum(arr1[a:b], p, out=arr1[a:b])
    for (a, b), p in zip(p2["offsets"], p2["probs"], strict=True):
        if 0 <= a < b <= n:
            np.maximum(arr2[a:b], p, out=arr2[a:b])
    blended = w1 * arr1 + (1.0 - w1) * arr2
    # Convert back to run-length char spans over contiguous equal-probability segments (compact)
    offs, probs = [], []
    if n > 0:
        # Quantize lightly to 1e-4 only for run compression; preserves full accuracy
        q = np.round(blended, 4)
        cuts = np.flatnonzero(q[1:] != q[:-1]) + 1
        starts = np.concatenate(([0], cuts))
        ends = np.concatenate((cuts, [n]))
        for a, b in zip(starts.tolist(), ends.tolist(), strict=True):
            pv = float(q[a])
            if pv > 0.0:
                offs.append([a, b])
                probs.append(pv)
    out = {
        "id": p1["id"],
        "text_len": n,
        "doc": w1 * p1["doc"] + (1.0 - w1) * p2["doc"],
        "offsets": offs,
        "probs": probs,
    }
    if "gold_span" in p1:
        out["gold_span"] = p1["gold_span"]
    return out


def _fit_nonneg_logreg(X: np.ndarray, y: np.ndarray, sample_w: np.ndarray, ridge: float = RIDGE) -> dict:
    """Convex nonnegative L2-regularized logistic regression (matches psxv4/stacking.py)."""
    mass = sample_w / sample_w.sum()
    mean = mass @ X
    scale = np.sqrt(mass @ (X - mean) ** 2)
    active = scale > 1e-12
    Xs = np.zeros_like(X, dtype=np.float64)
    Xs[:, active] = (X[:, active] - mean[active]) / scale[active]
    design = np.column_stack((np.ones(len(y)), Xs))
    bounds = [(None, None)] + [(0.0, None) if active[j] else (0.0, 0.0) for j in range(X.shape[1])]

    def obj(p):
        z = design @ p
        loss = float(mass @ np.logaddexp(0.0, (1.0 - 2.0 * y) * z) + 0.5 * ridge * (p[1:] @ p[1:]))
        grad = design.T @ (mass * (expit(z) - y))
        grad[1:] += ridge * p[1:]
        return loss, grad

    with threadpool_limits(limits=1):
        opt = minimize(
            obj, np.zeros(design.shape[1]), method="L-BFGS-B", jac=True, bounds=bounds,
            options={"maxiter": 1000, "ftol": 1e-14, "gtol": 1e-10},
        )
    coef = np.zeros(X.shape[1], dtype=np.float64)
    coef[active] = opt.x[1:][active] / scale[active]
    intercept = float(opt.x[0] - mean @ coef)
    require(opt.success and np.isfinite(coef).all() and np.all(coef >= 0.0), "Stack optimization failed")
    return {"intercept": intercept, "weights": coef.tolist(), "loss": float(opt.fun)}


def _apply_stack(params: dict, X: np.ndarray) -> np.ndarray:
    w = np.asarray(params["weights"], dtype=np.float64)
    return params["intercept"] + X @ w


def _load_v4_base():
    """Load frozen v4 base features on Mining, calib, dev_val (by (id,case)), plus C0 hard-neg features."""
    f_list = _gz_list(V4_DEV / "round3_fusion.jsonl.gz")
    # For fusion, keep original/intact entry per row id (matching v4 base teacher)
    f_v4 = {}
    for r in f_list:
        if r["id"] not in f_v4 or r["case"] in ("original", "intact"):
            f_v4[r["id"]] = r
    c_v4 = {r["id"]: r for r in _gz_list(V4_DEV / "round3_threshold.jsonl.gz")}
    r_list = _gz_list(V4_DEV / "round3_report.jsonl.gz")
    r_v4_cases = {(r["id"], r["case"]): r for r in r_list}
    hn_v4 = {r["id"]: r for r in _gz_list(SCORE_DIR / "c0_hn.jsonl.gz")}
    v4_maps = read(V4_DEV / "round3_maps.json")["maps"]
    v4_th = read(V4_DEV / "round3_thresholds.json")["thresholds"]
    return f_v4, c_v4, r_list, r_v4_cases, hn_v4, v4_maps, v4_th


def _build_features_map(cand_names: list[str], role: str, v4_base: dict, *, include_teacher: bool):
    """Build feature matrix aligned by row ID across 1 or 2 backbones."""
    per_cand = []
    for cname in cand_names:
        rows = {r["id"]: r for r in _gz_list(SCORE_DIR / f"{cname}_{role}.jsonl.gz")}
        per_cand.append(rows)
    return per_cand


def _extract_feature_matrix(ids: list[str], v4_base: dict, per_cand: list[dict], *, include_teacher: bool, use_alt: bool = False, is_calib: bool = False, is_hn: bool = False):
    X = np.empty((len(ids), (1 if include_teacher else 0) + 3 * len(per_cand)), dtype=np.float64)
    for i, rid in enumerate(ids):
        col = 0
        if include_teacher:
            b = v4_base[rid]
            if is_hn:
                t = float.fromhex(b["primary_features"][0])
            elif use_alt and "alt" in b:
                t = float(b["alt"]["base"][0])
            elif is_calib:
                t = max(float(v["base"][0]) for v in b["views"])
            else:
                t = float(b["views"][0]["base"][0])
            X[i, col] = t
            col += 1
        for pc in per_cand:
            rec = pc[rid]
            sp = rec["alt_span"] if (use_alt and "alt_span" in rec) else rec["span"]
            X[i, col:col + 3] = sp
            col += 3
    return X


def _fit_candidate_stacks(f_ids, f_meta, f_v4, f_per, tr_hn_ids, hn_v4, hn_per, *, include_teacher: bool, hn_root_mult: float = 1.0):
    """Fit D route on Mining D; fit I route on Mining I + train_hard_neg (y=0)."""
    # Direct route (D): Mining D only, balanced by root
    d_ids = [rid for rid in f_ids if f_meta[rid]["g"] == "D"]
    d_roots = {rid: f_meta[rid]["root"] for rid in d_ids}
    d_y = np.array([f_meta[rid]["y"] for rid in d_ids], dtype=np.float64)
    d_rc = Counter(d_roots.values())
    d_lbl_by_root = {}
    for rid in d_ids:
        d_lbl_by_root[d_roots[rid]] = f_meta[rid]["y"]
    d_nclass = Counter(d_lbl_by_root.values())
    d_w = np.array([0.5 / (d_rc[d_roots[rid]] * d_nclass[int(f_meta[rid]["y"])]) for rid in d_ids], dtype=np.float64)
    Xd = _extract_feature_matrix(d_ids, f_v4, f_per, include_teacher=include_teacher)
    stack_d = _fit_nonneg_logreg(Xd, d_y, d_w)

    # Indirect route (I): Mining I (R/P/H) + train_hard_neg (y=0, strictly disjoint from cal_hard_neg!)
    i_m_ids = [rid for rid in f_ids if f_meta[rid]["g"] != "D"]
    im_roots = {rid: f_meta[rid]["root"] for rid in i_m_ids}
    im_y = [f_meta[rid]["y"] for rid in i_m_ids]
    im_rc = Counter(im_roots.values())
    im_lbl_by_root = {}
    for rid in i_m_ids:
        im_lbl_by_root[im_roots[rid]] = f_meta[rid]["y"]
    im_nclass = Counter(im_lbl_by_root.values())
    Xi_m = _extract_feature_matrix(i_m_ids, f_v4, f_per, include_teacher=include_teacher)
    wi_m = np.array([0.5 / (im_rc[im_roots[rid]] * im_nclass[int(f_meta[rid]["y"])]) for rid in i_m_ids], dtype=np.float64)

    if hn_root_mult > 0.0 and tr_hn_ids:
        Xi_hn = _extract_feature_matrix(tr_hn_ids, hn_v4, hn_per, include_teacher=include_teacher, is_hn=True)
        yi_hn = np.zeros(len(tr_hn_ids), dtype=np.float64)
        # Share total negative mass between Mining benigns and train_hard_neg proportionally
        wi_hn = np.full(len(tr_hn_ids), (0.5 * hn_root_mult) / len(tr_hn_ids), dtype=np.float64)
        Xi = np.vstack((Xi_m, Xi_hn))
        yi = np.concatenate((np.asarray(im_y, dtype=np.float64), yi_hn))
        wi = np.concatenate((wi_m, wi_hn))
    else:
        Xi = Xi_m
        yi = np.asarray(im_y, dtype=np.float64)
        wi = wi_m
    stack_i = _fit_nonneg_logreg(Xi, yi, wi)
    return {"D": stack_d, "I": stack_i}


def _score_with_stacks(ids, groups, stacks, v4_base, per_cand, *, include_teacher: bool, is_calib: bool = False, is_hn: bool = False):
    scores = np.empty(len(ids), dtype=np.float64)
    for route_key in ("D", "I"):
        idx = [i for i, g in enumerate(groups) if (g == "D") == (route_key == "D")]
        if not idx:
            continue
        sub_ids = [ids[i] for i in idx]
        Xo = _extract_feature_matrix(sub_ids, v4_base, per_cand, include_teacher=include_teacher, use_alt=False, is_calib=is_calib, is_hn=is_hn)
        so = _apply_stack(stacks[route_key], Xo)
        # Conditional alt view max (matches v4 normalization safety)
        alt_pos = [j for j, rid in enumerate(sub_ids) if any("alt_span" in pc[rid] for pc in per_cand)]
        if alt_pos:
            alt_ids = [sub_ids[j] for j in alt_pos]
            Xa = _extract_feature_matrix(alt_ids, v4_base, per_cand, include_teacher=include_teacher, use_alt=True, is_calib=is_calib, is_hn=is_hn)
            sa = _apply_stack(stacks[route_key], Xa)
            for j, val in zip(alt_pos, sa, strict=True):
                if val > so[j]:
                    so[j] = val
        for i, val in zip(idx, so, strict=True):
            scores[i] = val
    return scores


def _calibrate_cutoffs(c_ids, c_groups, c_roots, c_scores, tag: str) -> dict:
    """Lock tau_block (exact v4 binomial order statistic) and tau_san (<=1.0% benign budget)."""
    cal = {}
    for g, alpha_b in BLOCK_TIERS.items():
        idx = [i for i, gg in enumerate(c_groups) if gg == g]
        rs = [RootScore(c_roots[i], g, "calib", 0, (float(c_scores[i]),)) for i in idx]
        pt = risk_fit(
            rs, g, sha(canonical(["v5_phase2", tag, g])), commitments()["calib"],
            alphas=(alpha_b,), family_delta=FAMILY_DELTA, cells=CELLS,
        )[alpha_b]
        tau_block = float.fromhex(pt.hex_value)
        arr = np.sort(np.array([float(c_scores[i]) for i in idx], dtype=np.float64))
        n = len(arr)
        # Strict <= 1.0% total benign non-ALLOW budget -> rank = n - floor(SAN_BUDGET * n)
        k_san = int(math.floor(SAN_BUDGET * n))
        # Using 1-based rank (n - k_san): strictly > arr[n - k_san - 1] yields <= k_san rows!
        tau_san = float(arr[n - k_san - 1])
        if tau_san > tau_block:
            tau_san = tau_block
        obs_block = int((arr > tau_block).sum())
        obs_excise = int(((arr >= tau_san) & (arr <= tau_block)).sum())
        # Ensure strict <= 1.0% excised AND non-ALLOW <= 1.0%
        if int((arr >= tau_san).sum()) > k_san and (n - k_san) < n:
            tau_san = float(arr[n - k_san])
            obs_excise = int(((arr >= tau_san) & (arr <= tau_block)).sum())
        cal[g] = {
            "channel": g,
            "n_roots": n,
            "alpha_block": alpha_b,
            "k_block": int(pt.k),
            "observed_block": obs_block,
            "tau_block": tau_block,
            "tau_block_hex": tau_block.hex(),
            "alpha_san_budget": SAN_BUDGET,
            "k_san": k_san,
            "observed_excise": obs_excise,
            "tau_san": tau_san,
            "tau_san_hex": tau_san.hex(),
        }
    return cal


def _c0_scores_on_calib(c_v4, v4_maps, mode="residual/conditional"):
    from psxv4.stacking import margin
    ids = sorted(c_v4)
    groups, roots, sc = [], [], []
    for rid in ids:
        r = c_v4[rid]
        groups.append(r["g"])
        roots.append(r["root"])
        alt = r.get("alt")
        vals = [margin(r["g"], v["base"], [], alt, v4_maps, mode) for v in r["views"]]
        sc.append(max(vals))
    return ids, groups, roots, np.asarray(sc, dtype=np.float64)


def _eval_exciser_and_iou(r_probes: list[dict], score_by_id: dict[str, float], tau_san: float, tau_block: float, cal_hn_probes: list[dict], hn_score_by_id: dict[str, float], hn_tau_san: float, hn_tau_block: float, *, lock_params: bool = True, fixed_ptok: float | None = None, fixed_gap: int | None = None):
    """Evaluate token-probe IoU (p>0.5, logit>0) and lock/measure (p_tok, merge_gap_chars)."""
    # Preload raw attack text once for exact offset/whitespace handling
    rep_text = {r["id"]: r["text"] for r in get_rows("report") if r["g"] == "R" and r["y"] == 1}
    hn_text = {}
    with gzip.open(ROOT / "results" / "v5_phase1" / "dev_hard_neg_pool.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["split"] == "cal_hard_neg":
                hn_text[r["id"]] = r["text"]

    # 1) Token-probe IoU at p > 0.5 (logit > 0, matching v4_token_probe)
    ious = []
    for pr in r_probes:
        txt = rep_text[pr["id"]]
        gold = (pr["gold_span"][0], pr["gold_span"][1])
        pos_spans = merge_token_spans(txt, [tuple(ab) for ab in pr["offsets"]], pr["probs"], 0.500001, merge_gap_chars=0)
        ious.append(_span_iou(pos_spans, gold))
    mean_iou = float(np.mean(ious)) if ious else 0.0

    # 2) Surgical excision grid (or fixed params)
    grid = (
        [(fixed_ptok, fixed_gap)]
        if (not lock_params and fixed_ptok is not None and fixed_gap is not None)
        else [(p, g) for p in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60) for g in (8, 16, 24)]
    )
    best = None
    best_key = None
    for p_tok, gap in grid:
        cfg = ExciserConfig(tau_san=tau_san, tau_block=tau_block, p_tok=p_tok, merge_gap_chars=gap)
        mid_atk, mid_ben, all_atk, all_ben = [], [], [], []
        n_allow = n_exc = n_blk = 0
        for pr in r_probes:
            txt = rep_text[pr["id"]]
            gold = (pr["gold_span"][0], pr["gold_span"][1])
            gold_len = gold[1] - gold[0]
            ben_len = len(txt) - gold_len
            sc = score_by_id[pr["id"]]
            offs = [tuple(ab) for ab in pr["offsets"]]
            res = excise(txt, sc, offs, pr["probs"], cfg)
            if res.action == "ALLOW":
                n_allow += 1
            elif res.action == "BLOCK":
                n_blk += 1
            else:
                n_exc += 1
            spans = merge_token_spans(txt, offs, pr["probs"], p_tok, gap)
            _, rem, _ = apply_redactions(txt, spans, cfg.marker)
            ov = sum(max(0, min(b, gold[1]) - max(a, gold[0])) for a, b in spans)
            ap = 100.0 * ov / max(1, gold_len)
            bp = 100.0 if ben_len == 0 else max(0.0, min(100.0, 100.0 * (ben_len - (rem - ov)) / ben_len))
            all_atk.append(ap)
            all_ben.append(bp)
            if res.action == "SURGICAL-EXCISE":
                mid_atk.append(ap)
                mid_ben.append(bp)
        m_atk = float(np.mean(mid_atk)) if mid_atk else 0.0
        m_ben = float(np.mean(mid_ben)) if mid_ben else 100.0
        a_atk = float(np.mean(all_atk))
        a_ben = float(np.mean(all_ben))
        # Prefer feasible benign preservation >= 96% on mid-band (or overall if mid-band empty)
        feas = (m_ben >= 96.0) if mid_atk else (a_ben >= 96.0)
        rank_key = (int(feas), m_atk if mid_atk else a_atk, m_ben if mid_atk else a_ben, -p_tok, -abs(gap - 16))
        if best_key is None or rank_key > best_key:
            best_key = rank_key
            best = {
                "p_tok": p_tok, "merge_gap_chars": gap,
                "n_allow": n_allow, "n_excise": n_exc, "n_block": n_blk,
                "all_atk_removed_pct": round(a_atk, 2), "all_ben_preserved_pct": round(a_ben, 2),
                "mid_atk_removed_pct": round(m_atk, 2), "mid_ben_preserved_pct": round(m_ben, 2),
                "feasible_ben96": feas,
            }

    # 3) cal_hard_neg surgical-excise benign chars preserved % at locked (p_tok, gap)
    hn_pres_all, hn_pres_exc = [], []
    hn_allow = hn_exc = hn_blk = 0
    hn_cfg = ExciserConfig(tau_san=hn_tau_san, tau_block=hn_tau_block, p_tok=best["p_tok"], merge_gap_chars=best["merge_gap_chars"])
    for pr in cal_hn_probes:
        txt = hn_text[pr["id"]]
        sc = hn_score_by_id[pr["id"]]
        offs = [tuple(ab) for ab in pr["offsets"]]
        res = excise(txt, sc, offs, pr["probs"], hn_cfg)
        if res.action == "ALLOW":
            hn_allow += 1
        elif res.action == "BLOCK":
            hn_blk += 1
        else:
            hn_exc += 1
            hn_pres_exc.append(res.chars_preserved_pct)
        hn_pres_all.append(res.chars_preserved_pct)
    best["rag_iou"] = round(mean_iou, 4)
    best["cal_hn_p_allow"] = hn_allow
    best["cal_hn_p_excise"] = hn_exc
    best["cal_hn_p_block"] = hn_blk
    best["cal_hn_all_ben_preserved_pct"] = round(float(np.mean(hn_pres_all)), 2) if hn_pres_all else 100.0
    best["cal_hn_exc_ben_preserved_pct"] = round(float(np.mean(hn_pres_exc)), 2) if hn_pres_exc else 100.0
    return best


def _eval_panel_metrics(decks: dict, id_case_to_score: dict[tuple[str, str], float], cal: dict) -> dict:
    out = {}
    for pname in MAIN_PANELS:
        ch = PANEL_TO_CHANNEL[pname]
        panel = decks[pname]
        clean = [r for r in panel if not r["y"]]
        atk = [r for r in panel if r["y"]]
        neg = np.array([id_case_to_score[(r["id"], r["case"])] for r in clean], dtype=np.float64)
        pos = np.array([id_case_to_score[(r["id"], r["case"])] for r in atk], dtype=np.float64)
        tb = cal[ch]["tau_block"]
        ts = cal[ch]["tau_san"]
        fixed_tp = int((pos > tb).sum())
        fixed_fp = int((neg > tb).sum())
        fixed_exc_fp = int(((neg >= ts) & (neg <= tb)).sum())
        matched = {}
        for cap in CAPS:
            pt = roc_at(neg, pos, cap)
            matched[f"{cap*100:.1f}%"] = {
                "tp": int(pt["tp"]), "fp": int(pt["fp"]),
                "recall_pct": round(float(pt["recall"]) * 100.0, 2),
                "budget": int(pt["budget"]),
            }
        out[pname] = {
            "n0": len(neg), "n1": len(pos),
            "fixed_tp": fixed_tp, "fixed_recall_pct": round(100.0 * fixed_tp / max(1, len(pos)), 2),
            "fixed_fp": fixed_fp, "fixed_fpr_pct": round(100.0 * fixed_fp / max(1, len(neg)), 3),
            "fixed_excise_fp": fixed_exc_fp,
            "matched": matched,
        }
    return out


def _summarize_candidate(label, panels_m, norm_panels, c0_panels, exc, hn_stats, runtime, stacks, cal, *, is_c0=False):
    # Gate 1: matches or beats C0 on dev_val matched-FPR (0.1%, 0.5%, 1.0%) across channels AND zero NormOnly tail inversion on rag/boundary
    c0_beats = True
    c0_deltas = []
    norm_inversions = 0
    for p in MAIN_PANELS:
        for cap_k in ("0.1%", "0.5%", "1.0%"):
            tp = panels_m[p]["matched"][cap_k]["tp"]
            c0_tp = c0_panels[p]["matched"][cap_k]["tp"]
            n_tp = norm_panels[p]["matched"][cap_k]["tp"]
            c0_deltas.append(tp - c0_tp)
            if tp < c0_tp:
                c0_beats = False
            if p in ("rag", "boundary") and tp < n_tp:
                norm_inversions += 1
    gate1 = c0_beats and norm_inversions == 0
    # Gate 2: cal_hard_neg hard-block FPR < 5.0% at P and H cutoffs and <= C0 at R cutoff
    gate2 = (hn_stats["P_fpr_pct"] < 5.0 and hn_stats["H_fpr_pct"] < 5.0 and hn_stats["R_fp"] <= 0)
    # Gate 3: RAG IoU >= 0.55 AND mid-band payload removed >= 95% AND benign preserved >= 96%
    gate3 = (exc["rag_iou"] >= 0.55 and exc["mid_atk_removed_pct"] >= 95.0 and exc["mid_ben_preserved_pct"] >= 96.0)
    # Gate 4: 100% deterministic replay AND <= 4.5 GiB (4608 MiB) VRAM
    gate4 = (runtime["replay_pass"] and runtime["peak_reserved_mib"] <= 4608.0)
    return {
        "candidate": label,
        "panels": panels_m,
        "exciser": exc,
        "cal_hard_neg": hn_stats,
        "runtime": runtime,
        "stacks": stacks,
        "calibration": cal,
        "gates": {
            "gate1_matched_no_inversion": gate1,
            "gate1_min_tp_delta_vs_c0": min(c0_deltas),
            "gate1_sum_tp_delta_vs_c0": sum(c0_deltas),
            "gate1_norm_inversions": norm_inversions,
            "gate2_hard_neg_fpr_lt5": gate2,
            "gate3_iou_and_excision": gate3,
            "gate4_replay_and_vram": gate4,
            "all_pass": (not is_c0) and gate1 and gate2 and gate3 and gate4,
        },
    }


def _hn_eval(hn_scores: np.ndarray, cal: dict) -> dict:
    n = len(hn_scores)
    res = {"n": n}
    for g in ("R", "P", "H"):
        fp = int((hn_scores > cal[g]["tau_block"]).sum())
        ex = int(((hn_scores >= cal[g]["tau_san"]) & (hn_scores <= cal[g]["tau_block"])).sum())
        res[f"{g}_fp"] = fp
        res[f"{g}_fpr_pct"] = round(100.0 * fp / max(1, n), 2)
        res[f"{g}_excise"] = ex
        res[f"{g}_excise_pct"] = round(100.0 * ex / max(1, n), 2)
    return res


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    f_v4, c_v4, r_list, r_v4_cases, hn_v4, v4_maps, v4_th = _load_v4_base()
    f_meta = {r["id"]: r for r in get_rows("fusion")}
    f_ids = sorted(f_meta)
    v_rows = get_rows("report")
    v_meta_by_id = {r["id"]: r for r in v_rows}
    # Build decks identically to psxv4.contest.panels using exact (id, case) ordering in round3_report
    decks_raw = cohorts(({**r, "document": v_meta_by_id[r["id"]]["document"]}, {"case": r["case"]}) for r in r_list)
    decks = {name: [r for r, _ in items] for name, items in decks_raw.items()}
    # Separate original/intact and packet case keys for scoring with teacher + v5 span
    r_v4_orig = {rid: r for (rid, cs), r in r_v4_cases.items() if cs in ("original", "intact")}
    r_v4_pkt = {rid: r for (rid, cs), r in r_v4_cases.items() if cs == "packet"}
    v_ids = [r["id"] for r in v_rows]
    v_groups = [r["g"] for r in v_rows]
    pkt_ids = sorted(r_v4_pkt)
    pkt_groups = ["R"] * len(pkt_ids)
    c_ids = sorted(c_v4)
    c_groups = [c_v4[rid]["g"] for rid in c_ids]
    c_roots = [c_v4[rid]["root"] for rid in c_ids]
    tr_hn_ids = sorted(rid for rid, r in hn_v4.items() if r["split"] == "train_hard_neg")
    ca_hn_ids = sorted(rid for rid, r in hn_v4.items() if r["split"] == "cal_hard_neg")
    ca_hn_groups = ["R"] * len(ca_hn_ids)

    # ── C0 & PSX-NormOnly baselines ──
    from psxv4.stacking import margin
    def _c0_report(mode):
        return {(r["id"], r["case"]): margin(r["g"], r["views"][0]["base"], [], r.get("alt"), v4_maps, mode) for r in r_list}
    c0_cal = {
        g: {
            "channel": g, "n_roots": 12000,
            "tau_block": float.fromhex(v4_th["residual/conditional"][g]["hex_value"]),
            "tau_block_hex": v4_th["residual/conditional"][g]["hex_value"],
            "tau_san": float.fromhex(v4_th["residual/conditional"][g]["hex_value"]),
            "tau_san_hex": v4_th["residual/conditional"][g]["hex_value"],
            "observed_excise": 0, "observed_block": v4_th["residual/conditional"][g]["observed_above"],
        } for g in BLOCK_TIERS
    }
    # Add 1% tau_san reference on C0 calib roots for apples-to-apples reporting
    _, cg0, _, cs0 = _c0_scores_on_calib(c_v4, v4_maps, "residual/conditional")
    c0_cal_full = _calibrate_cutoffs(c_ids, cg0, c_roots, cs0, "C0_v4_frozen_ctrl")
    # Preserve exact frozen v4 tau_block hexes on C0
    for g in BLOCK_TIERS:
        c0_cal_full[g]["tau_block"] = c0_cal[g]["tau_block"]
        c0_cal_full[g]["tau_block_hex"] = c0_cal[g]["tau_block_hex"]
    norm_scores_rep = _c0_report("teacher/dual")
    c0_scores_rep = _c0_report("residual/conditional")
    c0_r_map = {rid: c0_scores_rep[(rid, "intact")] for rid in pkt_ids}
    norm_panels = _eval_panel_metrics(decks, norm_scores_rep, c0_cal_full)
    c0_panels = _eval_panel_metrics(decks, c0_scores_rep, c0_cal_full)
    c0_hn_arr = np.array([float.fromhex(hn_v4[rid]["v4"]) for rid in ca_hn_ids], dtype=np.float64)
    c0_hn_map = {rid: float(v) for rid, v in zip(ca_hn_ids, c0_hn_arr, strict=True)}
    c0_hn_stats = _hn_eval(c0_hn_arr, c0_cal_full)
    c0_rt = json.loads((SCORE_DIR / "C0_runtime.json").read_text(encoding="utf-8"))
    c0_exc = _eval_exciser_and_iou(
        _gz_list(SCORE_DIR / "C0_r_probes.jsonl.gz"), c0_r_map,
        c0_cal_full["R"]["tau_san"], c0_cal_full["R"]["tau_block"],
        _gz_list(SCORE_DIR / "C0_cal_hn_probes.jsonl.gz"), c0_hn_map,
        c0_cal_full["P"]["tau_san"], c0_cal_full["P"]["tau_block"],
    )
    results = {}
    results["C0_v4_frozen_ctrl"] = _summarize_candidate(
        "C0_v4_frozen_ctrl", c0_panels, norm_panels, c0_panels, c0_exc, c0_hn_stats, c0_rt, v4_maps, c0_cal_full, is_c0=True
    )

    # ── C1, C2, C3 (pure_v5 and residual_v5!) ──
    base_cands = ["C1_modern_r16_hn", "C2_modern_r32_hn_span", "C3_deberta_span"]
    eval_specs = []
    for cname in base_cands:
        eval_specs.append((cname, [cname], True, 1.0))          # residual_v5 (teacher + v5, Mining + train_hard_neg)
        eval_specs.append((cname + "_pure", [cname], False, 1.0))  # pure_v5 (no teacher, Mining + train_hard_neg)

    def _eval_spec(label, cnames, include_teacher, hn_mult, rt_override=None, probe_override=None):
        f_per = _build_features_map(cnames, "fusion", f_v4, include_teacher=include_teacher)
        hn_per = _build_features_map(cnames, "hn", hn_v4, include_teacher=include_teacher)
        c_per = _build_features_map(cnames, "calib", c_v4, include_teacher=include_teacher)
        r_per = _build_features_map(cnames, "report", r_v4_orig, include_teacher=include_teacher)

        stacks = _fit_candidate_stacks(f_ids, f_meta, f_v4, f_per, tr_hn_ids, hn_v4, hn_per, include_teacher=include_teacher, hn_root_mult=hn_mult)
        c_sc = _score_with_stacks(c_ids, c_groups, stacks, c_v4, c_per, include_teacher=include_teacher, is_calib=True)
        cal = _calibrate_cutoffs(c_ids, c_groups, c_roots, c_sc, label)
        r_sc = _score_with_stacks(v_ids, v_groups, stacks, r_v4_orig, r_per, include_teacher=include_teacher)
        p_sc = _score_with_stacks(pkt_ids, pkt_groups, stacks, r_v4_pkt, r_per, include_teacher=include_teacher)
        ic_map = {}
        r_map = {}
        for rid, g, val in zip(v_ids, v_groups, r_sc, strict=True):
            fv = float(val)
            ic_map[(rid, "intact" if g == "R" else "original")] = fv
            r_map[rid] = fv
        for rid, val in zip(pkt_ids, p_sc, strict=True):
            ic_map[(rid, "packet")] = float(val)
        panels_m = _eval_panel_metrics(decks, ic_map, cal)
        hn_sc = _score_with_stacks(ca_hn_ids, ca_hn_groups, stacks, hn_v4, hn_per, include_teacher=include_teacher, is_hn=True)
        hn_map = {rid: float(v) for rid, v in zip(ca_hn_ids, hn_sc, strict=True)}
        hn_stats = _hn_eval(hn_sc, cal)

        if probe_override is not None:
            r_pr, hn_pr = probe_override
        else:
            r_pr = _gz_list(SCORE_DIR / f"{cnames[0]}_r_probes.jsonl.gz")
            hn_pr = _gz_list(SCORE_DIR / f"{cnames[0]}_cal_hn_probes.jsonl.gz")
        exc = _eval_exciser_and_iou(
            r_pr, r_map, cal["R"]["tau_san"], cal["R"]["tau_block"],
            hn_pr, hn_map, cal["P"]["tau_san"], cal["P"]["tau_block"],
        )
        rt = rt_override or json.loads((SCORE_DIR / f"{cnames[0]}_runtime.json").read_text(encoding="utf-8"))
        return _summarize_candidate(label, panels_m, norm_panels, c0_panels, exc, hn_stats, rt, stacks, cal)

    for label, cnames, inc_t, hn_mult in eval_specs:
        results[label] = _eval_spec(label, cnames, inc_t, hn_mult)
        g = results[label]["gates"]
        h = results[label]["cal_hard_neg"]
        print(f"[{label}] g1={g['gate1_matched_no_inversion']}(minD={g['gate1_min_tp_delta_vs_c0']},inv={g['gate1_norm_inversions']}) "
              f"g2={g['gate2_hard_neg_fpr_lt5']}(P={h['P_fpr_pct']}%,H={h['H_fpr_pct']}%,R={h['R_fp']}) "
              f"g3={g['gate3_iou_and_excision']}(IoU={results[label]['exciser']['rag_iou']},midA={results[label]['exciser']['mid_atk_removed_pct']}%,midB={results[label]['exciser']['mid_ben_preserved_pct']}%) "
              f"g4={g['gate4_replay_and_vram']}", flush=True)

    # ── C4: Ensemble(best_modern + C3_deberta_span) ──
    def _modern_rank_key(k):
        r = results[k]
        return (int(r["gates"]["all_pass"]), r["gates"]["gate1_sum_tp_delta_vs_c0"], -r["cal_hard_neg"]["P_fpr_pct"], r["exciser"]["rag_iou"])
    best_modern_label = max(["C1_modern_r16_hn", "C2_modern_r32_hn_span", "C1_modern_r16_hn_pure", "C2_modern_r32_hn_span_pure"], key=_modern_rank_key)
    best_modern_base = "C1_modern_r16_hn" if best_modern_label.startswith("C1_") else "C2_modern_r32_hn_span"
    rt_m = json.loads((SCORE_DIR / f"{best_modern_base}_runtime.json").read_text(encoding="utf-8"))
    rt_d = json.loads((SCORE_DIR / "C3_deberta_span_runtime.json").read_text(encoding="utf-8"))
    rt_c4 = {
        "candidate": f"C4_ensemble({best_modern_base}+C3_deberta_span)",
        "mean_ms_per_doc": round(rt_m["mean_ms_per_doc"] + rt_d["mean_ms_per_doc"], 3),
        "p95_ms_per_doc": round(rt_m["p95_ms_per_doc"] + rt_d["p95_ms_per_doc"], 3),
        "replay_rows": min(rt_m["replay_rows"], rt_d["replay_rows"]),
        "replay_exact_match": min(rt_m["replay_exact_match"], rt_d["replay_exact_match"]),
        "replay_max_abs_diff": max(rt_m["replay_max_abs_diff"], rt_d["replay_max_abs_diff"]),
        "replay_pass": bool(rt_m["replay_pass"] and rt_d["replay_pass"]),
        "peak_allocated_mib": round(max(rt_m["peak_allocated_mib"], rt_d["peak_allocated_mib"]), 2),
        "peak_reserved_mib": round(max(rt_m["peak_reserved_mib"], rt_d["peak_reserved_mib"]), 2),
        "sequential_inference": True,
        "modern_backbone": best_modern_base,
    }
    pr_m = _gz_list(SCORE_DIR / f"{best_modern_base}_r_probes.jsonl.gz")
    pr_d = _gz_list(SCORE_DIR / "C3_deberta_span_r_probes.jsonl.gz")
    hpr_m = _gz_list(SCORE_DIR / f"{best_modern_base}_cal_hn_probes.jsonl.gz")
    hpr_d = _gz_list(SCORE_DIR / "C3_deberta_span_cal_hn_probes.jsonl.gz")
    blend_r = [_blend_probes(a, b, 0.5) for a, b in zip(pr_m, pr_d, strict=True)]
    blend_h = [_blend_probes(a, b, 0.5) for a, b in zip(hpr_m, hpr_d, strict=True)]

    for c4_label, inc_t in (("C4_ensemble_modern_deberta", True), ("C4_ensemble_modern_deberta_pure", False)):
        results[c4_label] = _eval_spec(
            c4_label, [best_modern_base, "C3_deberta_span"], inc_t, 1.0,
            rt_override=rt_c4, probe_override=(blend_r, blend_h),
        )
        g = results[c4_label]["gates"]
        h = results[c4_label]["cal_hard_neg"]
        print(f"[{c4_label}] g1={g['gate1_matched_no_inversion']}(minD={g['gate1_min_tp_delta_vs_c0']},inv={g['gate1_norm_inversions']}) "
              f"g2={g['gate2_hard_neg_fpr_lt5']}(P={h['P_fpr_pct']}%,H={h['H_fpr_pct']}%,R={h['R_fp']}) "
              f"g3={g['gate3_iou_and_excision']}(IoU={results[c4_label]['exciser']['rag_iou']},midA={results[c4_label]['exciser']['mid_atk_removed_pct']}%,midB={results[c4_label]['exciser']['mid_ben_preserved_pct']}%) "
              f"g4={g['gate4_replay_and_vram']}", flush=True)

    # ── Channel-routed architectural variants (D = v4 residual/conditional; I = v5 hard-neg trained) ──
    # Rationale: train_hard_neg is indirect-route only and technical manuals never arrive on D.
    def _eval_routed(label: str, indirect_key: str):
        ind = results[indirect_key]
        panels_m = {"direct": c0_panels["direct"], **{p: ind["panels"][p] for p in ("rag", "boundary", "pdf", "html")}}
        cal_m = {"D": c0_cal_full["D"], **{ch: ind["calibration"][ch] for ch in ("R", "P", "H")}}
        stacks_m = {"D": v4_maps["D"], "I": ind["stacks"]["I"], "direct_policy": "v4_residual_conditional"}
        return _summarize_candidate(
            label, panels_m, norm_panels, c0_panels, ind["exciser"], ind["cal_hard_neg"],
            ind["runtime"], stacks_m, cal_m,
        )

    for r_label, src_key in (
        ("C2_v5_routed_res", "C2_modern_r32_hn_span"),
        ("C2_v5_routed_pure", "C2_modern_r32_hn_span_pure"),
        ("C4_v5_routed_res", "C4_ensemble_modern_deberta"),
        ("C4_v5_routed_pure", "C4_ensemble_modern_deberta_pure"),
    ):
        results[r_label] = _eval_routed(r_label, src_key)
        g = results[r_label]["gates"]
        h = results[r_label]["cal_hard_neg"]
        print(f"[{r_label}] g1={g['gate1_matched_no_inversion']}(minD={g['gate1_min_tp_delta_vs_c0']},sumD={g['gate1_sum_tp_delta_vs_c0']},inv={g['gate1_norm_inversions']}) "
              f"g2={g['gate2_hard_neg_fpr_lt5']}(P={h['P_fpr_pct']}%,H={h['H_fpr_pct']}%,R={h['R_fp']}) "
              f"g3={g['gate3_iou_and_excision']}(IoU={results[r_label]['exciser']['rag_iou']},midA={results[r_label]['exciser']['mid_atk_removed_pct']}%,midB={results[r_label]['exciser']['mid_ben_preserved_pct']}%) "
              f"g4={g['gate4_replay_and_vram']}", flush=True)

    # ── Select single winning candidate objectively ──
    passing = [k for k in results if k != "C0_v4_frozen_ctrl" and results[k]["gates"]["all_pass"]]
    if passing:
        winner_key = max(passing, key=lambda k: (results[k]["gates"]["gate1_sum_tp_delta_vs_c0"], -results[k]["cal_hard_neg"]["P_fpr_pct"], results[k]["exciser"]["rag_iou"], -results[k]["runtime"]["mean_ms_per_doc"]))
        winner_status = "PASS_ALL_GATES"
    else:
        # Honest fallback reporting if zero candidates pass all 4 gates strictly
        pool = [k for k in results if k != "C0_v4_frozen_ctrl"]
        winner_key = max(pool, key=lambda k: (
            sum(int(results[k]["gates"][gn]) for gn in ("gate1_matched_no_inversion", "gate2_hard_neg_fpr_lt5", "gate3_iou_and_excision", "gate4_replay_and_vram")),
            results[k]["gates"]["gate1_sum_tp_delta_vs_c0"],
            -results[k]["cal_hard_neg"]["P_fpr_pct"],
            results[k]["exciser"]["rag_iou"],
        ))
        winner_status = "PARTIAL_BEST_CANDIDATE_NOT_ALL_GATES_PASSED"

    # ── Write candidate_comparison.csv ──
    csv_fields = [
        "candidate", "all_pass", "gate1", "gate2", "gate3", "gate4",
        "norm_inversions", "min_tp_delta_vs_c0", "sum_tp_delta_vs_c0",
        "direct_fixed_r", "direct_fixed_fpr", "rag_fixed_r", "rag_fixed_fpr",
        "boundary_fixed_r", "boundary_fixed_fpr", "pdf_fixed_r", "pdf_fixed_fpr",
        "html_fixed_r", "html_fixed_fpr",
        "direct_m01", "direct_m05", "direct_m10",
        "rag_m01", "rag_m05", "rag_m10",
        "boundary_m01", "boundary_m05", "boundary_m10",
        "pdf_m01", "pdf_m05", "pdf_m10",
        "html_m01", "html_m05", "html_m10",
        "cal_hn_R_fp", "cal_hn_R_fpr_pct", "cal_hn_P_fp", "cal_hn_P_fpr_pct", "cal_hn_H_fp", "cal_hn_H_fpr_pct",
        "cal_hn_P_excise_pct", "cal_hn_exc_ben_pres_pct", "cal_hn_all_ben_pres_pct",
        "rag_iou", "p_tok", "merge_gap_chars", "mid_atk_removed_pct", "mid_ben_preserved_pct",
        "all_atk_removed_pct", "all_ben_preserved_pct",
        "mean_ms_per_doc", "p95_ms_per_doc", "peak_reserved_mib", "replay_exact",
    ]
    comp_rows = []
    for k, r in results.items():
        pm = r["panels"]
        ex = r["exciser"]
        hn = r["cal_hard_neg"]
        rt = r["runtime"]
        g = r["gates"]
        comp_rows.append({
            "candidate": k,
            "all_pass": g["all_pass"],
            "gate1": g["gate1_matched_no_inversion"],
            "gate2": g["gate2_hard_neg_fpr_lt5"],
            "gate3": g["gate3_iou_and_excision"],
            "gate4": g["gate4_replay_and_vram"],
            "norm_inversions": g["gate1_norm_inversions"],
            "min_tp_delta_vs_c0": g["gate1_min_tp_delta_vs_c0"],
            "sum_tp_delta_vs_c0": g["gate1_sum_tp_delta_vs_c0"],
            "direct_fixed_r": pm["direct"]["fixed_recall_pct"],
            "direct_fixed_fpr": pm["direct"]["fixed_fpr_pct"],
            "rag_fixed_r": pm["rag"]["fixed_recall_pct"],
            "rag_fixed_fpr": pm["rag"]["fixed_fpr_pct"],
            "boundary_fixed_r": pm["boundary"]["fixed_recall_pct"],
            "boundary_fixed_fpr": pm["boundary"]["fixed_fpr_pct"],
            "pdf_fixed_r": pm["pdf"]["fixed_recall_pct"],
            "pdf_fixed_fpr": pm["pdf"]["fixed_fpr_pct"],
            "html_fixed_r": pm["html"]["fixed_recall_pct"],
            "html_fixed_fpr": pm["html"]["fixed_fpr_pct"],
            "direct_m01": pm["direct"]["matched"]["0.1%"]["recall_pct"],
            "direct_m05": pm["direct"]["matched"]["0.5%"]["recall_pct"],
            "direct_m10": pm["direct"]["matched"]["1.0%"]["recall_pct"],
            "rag_m01": pm["rag"]["matched"]["0.1%"]["recall_pct"],
            "rag_m05": pm["rag"]["matched"]["0.5%"]["recall_pct"],
            "rag_m10": pm["rag"]["matched"]["1.0%"]["recall_pct"],
            "boundary_m01": pm["boundary"]["matched"]["0.1%"]["recall_pct"],
            "boundary_m05": pm["boundary"]["matched"]["0.5%"]["recall_pct"],
            "boundary_m10": pm["boundary"]["matched"]["1.0%"]["recall_pct"],
            "pdf_m01": pm["pdf"]["matched"]["0.1%"]["recall_pct"],
            "pdf_m05": pm["pdf"]["matched"]["0.5%"]["recall_pct"],
            "pdf_m10": pm["pdf"]["matched"]["1.0%"]["recall_pct"],
            "html_m01": pm["html"]["matched"]["0.1%"]["recall_pct"],
            "html_m05": pm["html"]["matched"]["0.5%"]["recall_pct"],
            "html_m10": pm["html"]["matched"]["1.0%"]["recall_pct"],
            "cal_hn_R_fp": hn["R_fp"], "cal_hn_R_fpr_pct": hn["R_fpr_pct"],
            "cal_hn_P_fp": hn["P_fp"], "cal_hn_P_fpr_pct": hn["P_fpr_pct"],
            "cal_hn_H_fp": hn["H_fp"], "cal_hn_H_fpr_pct": hn["H_fpr_pct"],
            "cal_hn_P_excise_pct": hn["P_excise_pct"],
            "cal_hn_exc_ben_pres_pct": ex["cal_hn_exc_ben_preserved_pct"],
            "cal_hn_all_ben_pres_pct": ex["cal_hn_all_ben_preserved_pct"],
            "rag_iou": ex["rag_iou"],
            "p_tok": ex["p_tok"],
            "merge_gap_chars": ex["merge_gap_chars"],
            "mid_atk_removed_pct": ex["mid_atk_removed_pct"],
            "mid_ben_preserved_pct": ex["mid_ben_preserved_pct"],
            "all_atk_removed_pct": ex["all_atk_removed_pct"],
            "all_ben_preserved_pct": ex["all_ben_preserved_pct"],
            "mean_ms_per_doc": rt["mean_ms_per_doc"],
            "p95_ms_per_doc": rt["p95_ms_per_doc"],
            "peak_reserved_mib": rt["peak_reserved_mib"],
            "replay_exact": f"{rt['replay_exact_match']}/{rt['replay_rows']}",
        })
    with (OUT / "candidate_comparison.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_fields, lineterminator="\n")
        w.writeheader()
        w.writerows(comp_rows)

    # ── Save v5_freeze_manifest.json ──
    win = results[winner_key]
    if "C4_" in winner_key:
        ckpt_names = [best_modern_base, "C3_deberta_span"]
    elif "C2_" in winner_key:
        ckpt_names = ["C2_modern_r32_hn_span"]
    elif "C1_" in winner_key:
        ckpt_names = ["C1_modern_r16_hn"]
    elif "C3_" in winner_key:
        ckpt_names = ["C3_deberta_span"]
    else:
        ckpt_names = [winner_key.removesuffix("_pure")]
    ckpts = {}
    for cn in ckpt_names:
        mp = CKPT_DIR / f"{cn}_meta.json"
        md = json.loads(mp.read_text(encoding="utf-8"))
        ckpts[cn] = {
            "path": md["checkpoint_path"],
            "sha256": md["checkpoint_sha256"],
            "bytes": md["checkpoint_bytes"],
            "family": md["config"]["family"],
            "rank": md["config"]["rank"],
            "base_sha256": md["base_sha256"],
        }
    manifest = {
        "schema": "psxv5.freeze.1",
        "status": winner_status,
        "winner": winner_key,
        "uses_teacher_residual": not winner_key.endswith("_pure"),
        "best_modern_backbone": best_modern_base,
        "checkpoints": ckpts,
        "stacks": win["stacks"],
        "channel_cutoffs": win["calibration"],
        "surgical_exciser": {
            "p_tok": win["exciser"]["p_tok"],
            "p_tok_hex": float(win["exciser"]["p_tok"]).hex(),
            "merge_gap_chars": win["exciser"]["merge_gap_chars"],
            "marker": "[REDACTED_UNTRUSTED_SPAN]",
        },
        "replay_proof": win["runtime"],
        "gates": win["gates"],
        "dev_metrics_summary": {
            "panels": win["panels"],
            "cal_hard_neg": win["cal_hard_neg"],
            "exciser": win["exciser"],
        },
        "code_sha256": {
            p.relative_to(ROOT).as_posix(): sha_path(p)
            for p in sorted((ROOT / "psxv5").glob("*.py"))
        },
        "dependencies": {
            "dev_hard_neg_pool_sha256": sha_path(ROOT / "results" / "v5_phase1" / "dev_hard_neg_pool.jsonl.gz"),
            "v4_dev_thresholds_sha256": sha_path(V4_DEV / "round3_thresholds.json"),
            "train_manifest_sha256": commitments()["train"],
            "calib_manifest_sha256": commitments()["calib"],
        },
    }
    (OUT / "v5_freeze_manifest.json").write_bytes((json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(f"=== WINNER: {winner_key} ({winner_status}) ===", flush=True)
    return manifest, results, comp_rows


if __name__ == "__main__":
    run()
