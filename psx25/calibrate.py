"""One signed, simultaneous family of channel and format order statistics."""
from __future__ import annotations

import argparse
import math
from collections import Counter

from psxv2.artifacts import REPORTS, sha_path
from psxv2.observations import REFERENCE, number
from psxv2.protocol import GROUPS
from psxv2.risk import RootScore, Threshold, fit, rank_budget, upper

from .base import OUT, check, get_rows, save, signed
from .freeze import FROZEN, verify_frozen
from .fusion import METHODS
from .scored import evidence, pairs, path, score_file

CUTOFFS = OUT / "thresholds.json"
VERIFIED = OUT / "thresholds_verified.json"


def grouped(stream, forbidden):
    roots = {k: {g: [] for g in GROUPS} for k in METHODS}
    counts = {g: Counter() for g in GROUPS}
    seen = set()
    for row, sample in stream:
        root, g = row["root"], row["g"]
        check(row["fold"] == sample["fold"] == "calib" and not row["y"] and row["y"] == 0
              and root == sample["root"] and root not in seen and root not in forbidden
              and g == sample["g"] and g in GROUPS, "Leaked or duplicate calibration root")
        seen.add(root)
        n = len(sample["views"])
        check(n and (g != "D" or n == 1)
              and sample["case"] == ("packet" if g == "R" else "original"), "Wrong layouts")
        counts[g][str(n)] += 1
        for k in METHODS:
            z = tuple(number(v["scores"][k]) for v in sample["views"])
            roots[k][g].append(RootScore(root, g, row["fold"], row["y"], z))
    return roots, {g: dict(c) for g, c in counts.items()}


def load_data(*, replay):
    rows = get_rows("threshold")
    check(Counter(r["g"] for r in rows) == {g: 12000 for g in GROUPS}, "Calibration census")
    forbidden = {r["root"] for purpose in ("gradient", "fusion") for r in get_rows(purpose)}
    stats = score_file(rows, "threshold", replay=replay)
    roots, layouts = grouped(pairs(rows, "threshold", stats), forbidden)
    return stats, roots, layouts


def build(lock, roots):
    cfg = lock["study"]
    out = {}
    for k in METHODS:
        out[k] = {}
        for g in GROUPS:
            result = fit(roots[k][g], g, lock["method_sha256"][k], cfg["manifests"]["calib"],
                         alphas=cfg["tiers"], family_delta=cfg["familywise_delta"],
                         cells=cfg["cells"])
            out[k][g] = {str(a): t.record() for a, t in result.items()}
    return out


def previous(table):
    prior = signed(REPORTS / "calibration.json")
    check(all(table[k] == prior["thresholds"][k] for k in REFERENCE),
          "Frozen baseline order statistics differ")


def verify_cell(t, group, alpha, model, cfg):
    n = 12000
    epsilon = cfg["familywise_delta"]/cfg["cells"]
    budget = rank_budget(n, alpha, epsilon)
    check(t.channel == group and t.n == n and t.alpha == alpha and t.delta == epsilon
          and t.k == budget and budget >= 0 and t.rank == n-budget
          and t.fold_sha256 == cfg["manifests"]["calib"] and t.model_sha256 == model
          and t.upper_at_k == upper(budget, n, epsilon) <= alpha
          and upper(budget+1, n, epsilon) > alpha, "Invalid risk budget")
    if t.hex_value is None:
        check(t.forced > budget and t.status == "too_many_failures", "Inconsistent non-certificate")
    else:
        check(math.isfinite(number(t.hex_value)) and t.tied >= 1
              and t.forced <= t.observed_above <= budget
              and t.status == "engineering_iid_assumption_only", "Invalid threshold")


def verify_thresholds(*, require_replay=True):
    lock = verify_frozen()
    cfg = lock["study"]
    rec = signed(CUTOFFS)
    check(rec["freeze"] == sha_path(FROZEN) and rec["role"] == "calib"
          and rec["evidence"] == evidence("threshold") and not rec["assumption_verified"]
          and rec["scores"]["sha256"] == sha_path(path("threshold"))
          and set(rec["thresholds"]) == set(METHODS), "Calibration provenance")
    if require_replay:
        receipt = signed(VERIFIED)
        check(receipt["prior"] == sha_path(CUTOFFS) and receipt["identical"], "Unverified cutoffs")
    previous(rec["thresholds"])
    out = {}
    for k in METHODS:
        out[k] = {}
        for g in GROUPS:
            out[k][g] = {}
            for alpha in cfg["tiers"]:
                t = Threshold(**rec["thresholds"][k][g][str(alpha)])
                verify_cell(t, g, alpha, lock["method_sha256"][k], cfg)
                out[k][g][alpha] = t
    return out


def run():
    check(not CUTOFFS.exists() and not VERIFIED.exists(), "No calibration refits")
    lock = verify_frozen()
    inputs = evidence("threshold")
    stats, roots, counts = load_data(replay=False)
    table = build(lock, roots)
    previous(table)
    cfg = lock["study"]
    check(lock == verify_frozen() and inputs == evidence("threshold"), "Scoring drift")
    info = {"role": "calib", "freeze": sha_path(FROZEN), "evidence": inputs, "scores": stats,
            "layouts": counts, "thresholds": table, "strict_exceedance": True,
            "old_references_identical": True, "calibration_reused": True,
            "per_cell_delta": cfg["familywise_delta"]/cfg["cells"],
            "family_delta": cfg["familywise_delta"], "cells": cfg["cells"],
            "allocated": len(METHODS)*len(GROUPS)*len(cfg["tiers"]),
            "assumption": "iid benign roots, a frozen score and a common target distribution",
            "assumption_verified": False, "release": False}
    print("calibrated", save(CUTOFFS, info), info["allocated"], stats, counts)


def verify_order_statistics():
    """Read-only audit of the locked cutoffs. No refitting or choice of a rank."""
    check(not VERIFIED.exists(), "Verification exists")
    tables = verify_thresholds(require_replay=False)
    stats, roots, counts = load_data(replay=True)
    receipt = signed(CUTOFFS)
    check(stats == receipt["scores"] and counts == receipt["layouts"], "Changed scores")
    n = 0
    for k in METHODS:
        for g in GROUPS:
            ordered = sorted((r.worst() for r in roots[k][g]), reverse=True)
            for t in tables[k][g].values():
                pivot = ordered[t.k]
                fixed = pivot.hex() if math.isfinite(pivot) else None
                check(t.hex_value == fixed and (not fixed or
                      (t.observed_above == sum(x > pivot for x in ordered)
                       and t.tied == ordered.count(pivot))), "Order statistic drift")
                n += 1
    check(n == receipt["allocated"], "Missing threshold")
    print("independent rank arithmetic", save(VERIFIED, {"prior": sha_path(CUTOFFS),
          "identical": True, "recomputed_scores": stats, "cells": n,
          "comparison": "descending zero-index k vs strict exceedance", "release": False}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--verify", action="store_true")
    if cli.parse_args().verify:
        verify_order_statistics()
    else:
        run()
