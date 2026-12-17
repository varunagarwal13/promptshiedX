"""Post-hoc sensitivity of frozen operating recall to whole-component resampling."""
from __future__ import annotations

import argparse

import numpy as np

from psxv2.analysis import cohorts, decisions
from psxv2.artifacts import sha_path

from .audit import after_assessment
from .base import OUT, check, get_rows, save, signed
from .calibrate import verify_thresholds
from .evaluate import VALIDATION, component_ledger
from .fusion import TARGETS
from .gate import PANELS, PRIMARY
from .scored import pairs

OUTPUT = OUT / "fixed_intervals.json"
FOCUS = (*TARGETS, "specialist_routed", "fused_local", "fused_no_delta")


def component_samples(index, labels, positive_masks, seed, reps):
    """Use precisely one multinomial draw per replicate for both labels and all methods."""
    ordered = sorted(set(index))
    n = len(ordered)
    y = np.asarray(labels)
    check(n >= 2 and reps > 0 and len(index) == len(y) and set(y) == {0, 1},
          "Insufficient components or labels")
    lookup = {c: i for i, c in enumerate(ordered)}
    codes = np.array([lookup[c] for c in index])
    # Collapse identical component multipliers before applying the draw.
    neg, pos = codes[y == 0], codes[y == 1]
    vectors = [np.bincount(c, minlength=n) for c in (neg, pos)]
    for mask in positive_masks:
        check(len(mask) == len(pos) and all(x in (True, False) for x in mask),
              "Incompatible decision vector")
        vectors.append(np.bincount(pos[np.asarray(mask, dtype=bool)], minlength=n))
    counts = np.column_stack(vectors)
    rng = np.random.default_rng(seed)
    p = np.full(n, 1/n)
    blocks = []
    for j in range(0, reps, 64):
        weights = rng.multinomial(n, p, size=min(64, reps-j))
        sampled = weights @ counts
        valid = sampled[(sampled[:, 0] > 0) & (sampled[:, 1] > 0)]
        blocks.append(valid[:, 2:] / valid[:, 1:2])
    return np.concatenate(blocks, axis=0)


def panel_result(name, panel, links, cfg, tables, result):
    group = PANELS[name]
    tier = cfg["tier"][group]
    scored = result["fixed"][name][str(tier)]
    labels = [r["y"] for r, _ in panel]
    index = [links[r["root"]] for r, _ in panel]
    masks = []
    for model in FOCUS:
        neg, pos = decisions(panel, model, tables[model][group][tier])
        saved = scored[model]["original"]
        check((sum(neg), sum(pos), len(neg), len(pos)) ==
              (saved["fp"], saved["tp"], saved["n0"], saved["n1"]), "Different fixed counts")
        masks.append(pos)
    sample = component_samples(index, labels, masks, cfg["bootstrap_seed"], cfg["bootstrap"])
    cluster = result["rankings"][name]["cluster_sensitivity"]["fused"]
    check(len(sample) == cfg["bootstrap"] - cluster["empty_label_draws"] > 0,
          "Inconsistent resampling support")
    fused = sample[:, FOCUS.index("fused")]
    def interval(x):
        return np.percentile(x, [2.5, 97.5]).tolist()
    output = {"tier": tier, "usable": len(sample), "components": len(set(index)),
              "recall95": {m: interval(sample[:, j]) for j, m in enumerate(FOCUS)},
              "fused_minus95": {m: interval(fused-sample[:, j]) for j, m in enumerate(FOCUS)
                                if m != "fused"}}
    if name == "direct":
        cutoff = cfg["target"]["direct_recall_inclusive"]
        output.update({"recall_target": cutoff, "draws_below_target": int(np.sum(fused < cutoff))})
    return output


def calculate():
    cfg = after_assessment()
    tables = verify_thresholds()
    result = signed(VALIDATION)
    rows = get_rows("report")
    links, source = component_ledger(rows)
    panels = cohorts(pairs(rows, "report", result["scores"]))
    return {"analysis": "post_hoc_fixed_recall", "role": "val_select", "affects_selection": False,
            "validation_sha256": sha_path(VALIDATION), "ledger": source, "release": False,
            "seed": cfg["bootstrap_seed"], "draws": cfg["bootstrap"], "independence_verified": False,
            "summary": "unadjusted percentile sensitivity under component resampling at fixed cutoffs",
            "panels": {k: panel_result(k, panels[k], links, cfg, tables, result) for k in PRIMARY}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    checking = cli.parse_args().check
    check(OUTPUT.exists() == checking, "Wrong diagnostic stage")
    observed = calculate()
    if checking:
        check(signed(OUTPUT) == observed, "Different fixed recall intervals")
    else:
        save(OUTPUT, observed)
    print("post hoc", sha_path(OUTPUT))
    for key, stats in observed["panels"].items():
        print(key, stats["usable"], stats["recall95"]["fused"], stats.get("draws_below_target"),
              stats["fused_minus95"])
