"""Follow the 60 audit cases after lock. No refit, individual text or exported cutoffs."""
from __future__ import annotations

import argparse
import math
from bisect import bisect_left, bisect_right

from psxv2.analysis import cohorts, score
from psxv2.artifacts import sha_path

from .audit import after_assessment
from .base import OUT, check, get_rows, save, signed
from .calibrate import verify_thresholds
from .evaluate import VALIDATION
from .fusion import TARGETS
from .gate import PANELS
from .scored import pairs

DEST = OUT / "tail_followup.json"


def rank_bounds(ascending, value):
    """One-based descending rank range, retaining tied controls together."""
    n = len(ascending)
    left, right = bisect_left(ascending, value), bisect_right(ascending, value)
    check(0 <= left < right <= n, "Selected outlier missing")
    return [n-right+1, n-left]


def follow(panel, method, selected, label, threshold, caps, stats):
    clean = sorted(score(x, method, 0) for r, x in panel if not r["y"])
    index = {r["id"]: (r["root"], score(x, method, label)) for r, x in panel if r["y"] == label}
    check(len({v["id"] for v in selected}) == len(selected) == 20 and all(
        v["id"] in index and index[v["id"]][0] == v["root"] for v in selected), "Different cases")
    observed = [index[v["id"]][1] for v in selected]
    check(all(map(math.isfinite, clean+observed)), "Failed reading in diagnostic")
    points = stats["systems"][method]["points"]
    counts = []
    for cap, point in zip(caps, points, strict=True):
        check(point["cap"] == cap and point["n0"] == len(clean) and point["feasible"],
              "Wrong panel budget")
        counts.append(sum(x > clean[-1-point["budget"]] for x in observed))
    record = {"count": len(observed), "matched_flags": counts,
              "fixed_flags": sum(bool(threshold.alerts(x)) for x in observed)}
    if not label:
        ranges = [rank_bounds(clean, z) for z in observed]
        record.update({"descending_clean_rank_bounds_in_previous_order": ranges,
                       "entirely_in_top20": sum(last <= 20 for first, last in ranges),
                       "tied_across_20": sum(first <= 20 < last for first, last in ranges)})
    return record


def calculate():
    cfg = after_assessment()
    validation = signed(VALIDATION)
    tables = verify_thresholds()
    audit = signed(OUT / "tail.json")
    data = cohorts(pairs(get_rows("report"), "report", validation["scores"]))
    groups = {}
    for label, item in audit["groups"].items():
        name = "rag" if label == "benign_intact" else "direct"
        group = PANELS[name]
        tier = cfg["tier"][group]
        groups[label] = {m: follow(data[name], m, item["entries"], int(name == "direct"),
                                   tables[m][group][tier], cfg["caps"], validation["rankings"][name])
                         for m in TARGETS}
    return {"analysis": "post_hoc_tracking_of_pre_fit_extremes", "role": "val_select",
            "audit": sha_path(OUT / "tail.json"), "validation": sha_path(VALIDATION),
            "caps": cfg["caps"], "tier": cfg["tier"], "groups": groups,
            "affects_selection": False, "release": False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    checking = cli.parse_args().check
    check(DEST.exists() == checking, "Wrong follow-up stage")
    result = calculate()
    if checking:
        check(signed(DEST) == result, "Changed case tracking")
    else:
        save(DEST, result)
    print("audit follow-up", sha_path(DEST))
    for label, group in result["groups"].items():
        print(label, {m: (r["matched_flags"], r["fixed_flags"], r.get("entirely_in_top20"),
                          r.get("descending_clean_rank_bounds_in_previous_order", [])[:2])
                      for m, r in group.items()})
