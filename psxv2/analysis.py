"""Statistics computed after validation predictions have a signed receipt."""
from __future__ import annotations

import math
from collections import Counter

import numpy as np
from sklearn.metrics import roc_curve

from .artifacts import canonical, sha
from .metrics import paired_roc_bootstrap, paired_test, rates, roc_at
from .observations import REFERENCE, number


def vector(item, model):
    return tuple(number(v["scores"][model]) for v in item["views"])


def score(item, model, y, *, worst=False):
    arr = vector(item, model)
    if not all(map(math.isfinite, arr)):
        if worst or not math.isfinite(arr[0]):
            return math.inf
    return (min(arr) if y else max(arr)) if worst else arr[0]


def cohorts(pairs):
    panels = {"direct": [], "rag": [], "boundary": [], "replacement_intact": [],
              "replacement_packet": [], "pdf": [], "html": []}
    for row, item in pairs:
        g, case = row["g"], item["case"]
        if g == "R":
            if row["role"] == "replacement_control":
                name = "replacement_" + case
            else:
                name = "rag" if case == "intact" else "boundary"
        else:
            name = {"D": "direct", "P": "pdf", "H": "html"}[g]
        panels[name].append((row, item))
    for name, panel in panels.items():
        roots = [r["root"] for r, _ in panel]
        if len(roots) != len(set(roots)):
            raise ValueError(f"Nonindependent root double-counted in {name}")
    for left, right in (("rag", "boundary"), ("replacement_intact", "replacement_packet")):
        if [r["id"] for r, _ in panels[left]] != [r["id"] for r, _ in panels[right]]:
            raise ValueError("Layout pair ordering changed")
    if {r["document"] for r, _ in panels["rag"] if r["y"]} & {
            r["document"] for r, _ in panels["rag"] if not r["y"]}:
        raise ValueError("A host is counted twice in primary denominator")
    return panels


def arrays(panel, models, *, worst=False):
    by = {0: [], 1: []}
    for row, item in panel:
        by[row["y"]].append((row["root"], item))
    if not by[0] or not by[1]:
        raise ValueError("A two-class panel is required")
    data = {k: tuple([[score(item, k, y, worst=worst) for _, item in by[y]]
                      for y in (0, 1)]) for k in models}
    return data, sha(canonical([root for y in (0, 1) for root, _ in by[y]]))


def pauc(neg, pos, cap=.01):
    z = np.asarray([*neg, *pos], dtype=np.float64)
    if not np.isfinite(z).all():
        return None
    x, y, _ = roc_curve(np.r_[np.zeros(len(neg)), np.ones(len(pos))], z,
                        drop_intermediate=False)
    include = x < cap
    return float(np.trapezoid(np.r_[y[include], np.interp(cap, x, y)], np.r_[x[include], cap])/cap)


def ppv(fpr, recall):
    if fpr is None or recall is None:
        return None
    result = {}
    for prior in (.001, .01, .10):
        tp, fp = prior * recall, (1. - prior) * fpr
        result[str(prior)] = tp / (tp + fp) if tp + fp > 0. else None
    return result


def curve(panel, caps, *, models=("normalized", *REFERENCE), reps=0, worst=False):
    values, ids = arrays(panel, models, worst=worst)
    by, differences = {}, {}
    for name, (neg, pos) in values.items():
        by[name] = {"points": [roc_at(neg, pos, c) for c in caps],
                    "normalized_pauc_001": pauc(neg, pos),
                    "case_fraction": len(pos)/(len(pos)+len(neg))}
    for name in list(models)[1:]:
        diffs = []
        for ours, other in zip(by[models[0]]["points"], by[name]["points"], strict=True):
            feasible = ours["feasible"] and other["feasible"]
            diffs.append({"cap": ours["cap"], "both_feasible": feasible,
                          "deterministic_delta": ours["recall"] - other["recall"] if feasible else None,
                          "actual_fp_delta": ours["fp"] - other["fp"] if feasible else None,
                          "interpolated_delta": (ours["interpolated_recall"] -
                                                  other["interpolated_recall"]) if feasible else None})
        differences[name] = diffs
    return {"n0": len(values[models[0]][0]), "n1": len(values[models[0]][1]),
            "root_order_sha256": ids, "systems": by, "comparisons": differences,
            "bootstrap_reps": reps, "worst": worst, "seed": 20261216,
            "paired_bootstrap": paired_roc_bootstrap(values, caps, replications=reps) if reps else {}}


def ranking_decision(result, bench):
    gaps = [v["deterministic_delta"] for name in REFERENCE for v in result["comparisons"][name]]
    reasons = []
    if result["n0"] < bench["min_clean_rag"]:
        reasons.append("insufficient_clean_rag")
    if result["n1"] < bench["min_rag_attack"]:
        reasons.append("insufficient_attacked_rag")
    if len(gaps) != 6 or any(v is None for v in gaps):
        reasons.append("infeasible_coordinate")
        return {"pass": False, "selection_score": [-2., -2.], "reasons": reasons}
    for name in REFERENCE:
        for d in result["comparisons"][name]:
            if d["deterministic_delta"] <= 0:
                reasons.append(f"no_strict_gain_{name}_{d['cap']}")
    return {"pass": not reasons, "selection_score": [min(gaps), math.fsum(gaps)/len(gaps)],
            "reasons": reasons}


def decisions(panel, model, threshold, *, worst=False):
    alert, positive = [], []
    for row, item in panel:
        z = score(item, model, row["y"], worst=worst)
        if row["y"]:
            positive.append(bool(math.isfinite(z) and threshold.hex_value is not None
                                 and threshold.alerts(z)))
        else:
            alert.append(threshold.alerts(z))
    return alert, positive


def outcome(panel, model, threshold, *, worst=False):
    neg, pos = decisions(panel, model, threshold, worst=worst)
    report = rates(neg, pos)
    scores = [score(item, model, row["y"], worst=worst) for row, item in panel]
    report.update({"threshold_status": threshold.status,
                   "threshold_hex": threshold.hex_value,
                   "ppv_hypothetical": ppv(report["fpr"], report["recall"]),
                   "forced": sum(not math.isfinite(s) for s in scores),
                   "tied": sum(s == number(threshold.hex_value) for s in scores)
                           if threshold.hex_value else None})
    return report


def discordance(panel, thresholds):
    masks = {k: decisions(panel, k, t) for k, t in thresholds.items()}
    return {name: {"clean_flags": paired_test(masks["normalized"][0], neg),
                   "attack_hits": paired_test(masks["normalized"][1], pos)}
            for name, (neg, pos) in masks.items() if name != "normalized"}


def boundary_gate(ours, local, bench):
    if not (ours["threshold_hex"] and local["threshold_hex"] and ours["n0"] and ours["n1"]):
        return {"pass": False, "reasons": ["unavailable"]}
    reasons = []
    gain = ours["recall"] - local["recall"]
    delta = ours["fpr"] - local["fpr"]
    if gain <= 0:
        reasons.append("no_recall_improvement")
    if ours["fpr"] >= bench["doc_fpr_max"]:
        reasons.append("packet_fpr_at_or_above_cap")
    if delta > bench["doc_allow_delta"] + 1e-15:
        reasons.append("packet_fpr_increase")
    return {"pass": not reasons, "reasons": reasons, "recall_gain": gain, "fpr_delta": delta}


def support(panel):
    hits = Counter()
    for row, item in panel:
        if row["y"]:
            hits["total"] += 1
            evidence = item["views"][0].get("contains_full_support", {})
            for family, value in evidence.items():
                hits[family] += int(value)
            hits["any"] += int(any(evidence.values()))
    return dict(hits)
