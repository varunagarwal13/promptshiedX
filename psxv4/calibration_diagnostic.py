"""Counterfactual rank budgets on the archived development scores."""
import argparse
from collections import defaultdict

from psx25.base import OUT, get_rows, signed
from psx25.scored import pairs
from psxv2.analysis import cohorts, outcome
from psxv2.artifacts import canonical, sha
from psxv2.observations import number
from psxv2.risk import RootScore, fit

from .ablation import ROOT

ALPHA = {"D": .005, "R": .001, "P": .005, "H": .005}
METHODS = ("solo", "fused")


def simulate():
    archive = signed(OUT / "thresholds.json")
    validation = signed(OUT / "validation.json")
    groups = defaultdict(list)
    for row, sample in pairs(get_rows("threshold"), "threshold", archive["scores"]):
        for method in METHODS:
            group = row["g"]
            groups[method, group].append(RootScore(
                row["root"], group, row["fold"], row["y"],
                tuple(number(v["scores"][method]) for v in sample["views"]),
            ))
    altered = {}
    for (method, group), roots in groups.items():
        if len(roots) != 12000:
            raise ValueError("Calibration census changed")
        original = archive["thresholds"][method][group][str(ALPHA[group])]
        result = fit(roots, group, original["model_sha256"], original["fold_sha256"],
                     alphas=(ALPHA[group],), cells=8)
        altered[method, group] = result[ALPHA[group]]

    panels = cohorts(pairs(get_rows("report"), "report", validation["scores"]))
    metrics = {}
    for name, panel in panels.items():
        if not panel:
            continue
        group = panel[0][0]["g"]
        metrics[name] = {m: outcome(panel, m, altered[m, group]) for m in METHODS}
    cells = {}
    for (method, group), value in sorted(altered.items()):
        cells[f"{method}/{group}"] = {
            **value.record(),
            "score": float.fromhex(value.hex_value) if value.hex_value else None,
            "previous_k": archive["thresholds"][method][group][str(ALPHA[group])]["k"],
        }
    return {"scope": "counterfactual on archived models, development only",
            "release_thresholds": False, "holdout_reads": 0,
            "family_cells": 8, "family_delta": .05,
            "signed_calibration_scores": archive["scores"]["sha256"],
            "signed_validation_scores": validation["scores"]["sha256"],
            "cells": cells, "validation": metrics}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--replay", action="store_true")
    args = cli.parse_args()
    path = ROOT / "results" / "v4_dev" / "calibration_diagnostic.json"
    data = canonical(simulate()) + b"\n"
    if args.replay:
        if path.read_bytes() != data:
            raise ValueError("Calibration diagnostic changed")
    else:
        with path.open("xb") as f:
            f.write(data)
    print(path.name, sha(data))


if __name__ == "__main__":
    main()
