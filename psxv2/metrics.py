"""Validation diagnostics. ROC points never provide a deployable threshold."""
from __future__ import annotations

import math
from decimal import Decimal

import numpy as np
from scipy.stats import binomtest


def interval(k, n):
    if not n:
        return None
    ci = binomtest(int(k), int(n)).proportion_ci(.95, method="exact")
    return [float(ci.low), float(ci.high)]


def rates(benign, attack):
    n0, n1 = len(benign), len(attack)
    fp, tp = sum(map(bool, benign)), sum(map(bool, attack))
    return {"n0": n0, "n1": n1, "fp": fp, "tp": tp, "fn": n1 - tp, "tn": n0 - fp,
            "fpr": fp / n0 if n0 else None, "recall": tp / n1 if n1 else None,
            "fp_iid_95": interval(fp, n0), "tp_iid_95": interval(tp, n1)}


def as_scores(negative, positive):
    if not len(negative) or not len(positive):
        raise ValueError("Both labels required")
    neg = np.asarray(negative, dtype=np.float64)
    pos = np.asarray(positive, dtype=np.float64)
    if neg.ndim != 1 or pos.ndim != 1:
        raise ValueError("Expected one root score per row")
    # Failed processing is a benign intervention and cannot earn a TP.
    return np.where(np.isfinite(neg), neg, np.inf), np.where(np.isfinite(pos), pos, -np.inf)


def roc_at(negative, positive, cap):
    """Upper deterministic staircase at floor(n0*cap) with ties kept together.

    Fractional ROC interpolation randomizes only across a tied boundary
    group. It is reported as a diagnostic, never used for routing.
    """
    if not 0 <= cap < 1:
        raise ValueError("Invalid ROC budget")
    neg, pos = as_scores(negative, positive)
    target = float(Decimal(str(cap)) * len(neg))
    limit = math.floor(target)
    bound = float(np.partition(-neg, limit)[limit]) * -1
    record = {"cap": cap, "n0": len(neg), "n1": len(pos), "budget": limit,
              "expected_budget": target, "resolution": 1 / len(neg),
              "forced_fp": int(np.isposinf(neg).sum()), "invalid_attack": int(np.isneginf(pos).sum())}
    if not math.isfinite(bound):
        return {**record, "feasible": False, "recall": None, "interpolated_recall": None}
    fp = int((neg > bound).sum())
    tp = int((pos > bound).sum())
    tied_neg = int((neg == bound).sum())
    tied_pos = int((pos == bound).sum())
    w = (target - fp) / tied_neg
    return {**record, "feasible": True, "fp": fp, "tp": tp, "fpr": fp / len(neg),
            "recall": tp / len(pos), "tied_negative": tied_neg, "tied_positive": tied_pos,
            "interpolation_weight": w, "interpolated_recall": (tp + tied_pos * w) / len(pos)}


def paired_roc_bootstrap(panels, caps, *, replications=10000, seed=20261216):
    """Paired, stratified percentile CI for differences on one observation per root.

    Input arrays must have been joined on identical root order. Recompute
    the score rank independently for each scorer in every replicate.
    """
    keys = list(panels)
    if len(keys) < 2:
        raise ValueError("Need at least two systems")
    data = [as_scores(*panels[k]) for k in keys]
    n0, n1 = map(len, data[0])
    if not all(len(a) == n0 and len(b) == n1 for a, b in data):
        raise ValueError("Unpaired sample sizes")
    budgets = [math.floor(Decimal(str(c)) * n0) for c in caps]
    rng = np.random.default_rng(seed)
    diff = np.full((len(data) - 1, len(caps), replications), np.nan)
    for start in range(0, replications, 64):
        stop = min(replications, start + 64)
        ii = rng.integers(n0, size=(stop - start, n0))
        jj = rng.integers(n1, size=(stop - start, n1))
        scores = []
        for neg, pos in data:
            neg_batch = -neg[ii]
            neg_batch.partition(budgets, axis=1)
            boundaries = -neg_batch[:, budgets]
            estimates = (pos[jj][:, None, :] > boundaries[:, :, None]).mean(axis=-1)
            estimates[~np.isfinite(boundaries)] = np.nan
            scores.append(estimates)
        for j in range(1, len(data)):
            diff[j - 1, :, start:stop] = (scores[0] - scores[j]).T
    return {k: [{"cap": c, "usable": int(np.isfinite(v).sum()),
                 "delta95": np.percentile(v, [2.5, 97.5]).tolist()
                 if np.isfinite(v).all() else None}
                for c, v in zip(caps, diff[j], strict=True)]
            for j, k in enumerate(keys[1:])}


def paired_test(left, right):
    if len(left) != len(right):
        raise ValueError("Unpaired sample lengths")
    wins = sum(bool(a) and not b for a, b in zip(left, right, strict=True))
    losses = sum(bool(b) and not a for a, b in zip(left, right, strict=True))
    p = binomtest(wins, wins + losses, .5).pvalue if wins + losses else 1.
    return {"left_only": int(wins), "right_only": int(losses), "p_exact": float(p)}
