"""Fit prespecified whole-root order statistics once after the local selection lock."""
from __future__ import annotations

from collections import Counter

from .artifacts import REPORTS, sha_path, write
from .freeze import method_id, selection
from .ledger import load_fold
from .observations import SYSTEMS, number
from .predict import locations, paired
from .protocol import GROUPS, sign_local
from .risk import RootScore, fit


def calibrate():
    lock = selection()
    alias = lock["alias"]
    target = REPORTS / "calibration.json"
    if target.exists():
        raise PermissionError("Order statistics were already fixed")
    rows = load_fold("calib", purpose="calibrate")
    if len(set(r["root"] for r in rows)) != len(rows) or any(r["y"] for r in rows):
        raise ValueError("Calibration roots are not unique benign trials")
    roots = {k: {g: [] for g in GROUPS} for k in SYSTEMS}
    layouts = {g: Counter() for g in GROUPS}
    for row, data in paired(alias, "calib", rows):
        g = row["g"]
        layouts[g][str(len(data["views"]))] += 1
        if g == "D" and len(data["views"]) != 1:
            raise ValueError("Direct turn repeated")
        for model in SYSTEMS:
            values = tuple(number(v["scores"][model]) for v in data["views"])
            roots[model][g].append(RootScore(row["root"], g, row["fold"], row["y"], values))
    if len(SYSTEMS) * len(GROUPS) * len(lock["tiers"]) > lock["cells"]:
        raise ValueError("Familywise budget exceeded")
    thresholds = {}
    for model in SYSTEMS:
        thresholds[model] = {}
        for g in GROUPS:
            series = roots[model][g]
            if not series:
                raise ValueError("Empty stratum")
            results = fit(series, g, method_id(model, lock), lock["manifests"]["calib"],
                          alphas=lock["tiers"], cells=lock["cells"], family_delta=lock["delta"])
            thresholds[model][g] = {str(a): t.record() for a, t in results.items()}
            print(model, g, [(t.n, t.k, t.forced, t.status) for t in results.values()])
    output = {"selection_sha256": sha_path(REPORTS / "selection.json"), "alias": alias,
              "evidence": [sha_path(locations(alias, "calib", x)[1]) for x in (False, True)],
              "root_layout_counts": {g: dict(v) for g, v in layouts.items()},
              "thresholds": thresholds, "comparison": "strict_greater_than",
              "input_role": "calib", "heldout": False, "release": False,
              "assumption": "independent identically distributed benign roots with a fixed score",
              "assumption_verified": False, "simultaneous_delta": lock["delta"],
              "per_cell_delta": lock["delta"] / lock["cells"], "reserved_cells": lock["cells"]}
    print("Thresholds", write(target, sign_local(output)))


if __name__ == "__main__":
    calibrate()
