"""Post-assessment influence diagnostic. No new fitting, rerouting or calibration."""
from __future__ import annotations

import argparse
from collections import Counter

from psxv2.analysis import cohorts, curve, outcome
from psxv2.artifacts import canonical, sha, sha_path
from psxv2.observations import REFERENCE

from .audit import after_assessment
from .base import OUT, check, get_rows, save, signed
from .calibrate import verify_thresholds
from .evaluate import VALIDATION, component_ledger
from .fusion import TARGETS
from .gate import PANELS, PRIMARY
from .scored import pairs

DEST = OUT / "component_influence.json"


def exclude_largest(panel, links):
    counts = Counter(links[r["root"]] for r, _ in panel if r["y"] == 1)
    check(len(counts) > 1, "Too few attack components")
    leader = min(counts, key=lambda k: (-counts[k], k))
    excluded = [(r, x) for r, x in panel if links[r["root"]] == leader]
    retained = [(r, x) for r, x in panel if links[r["root"]] != leader]
    check(sum(r["y"] for r, _ in excluded) == counts[leader]
          and {r["y"] for r, _ in retained} == {0, 1}, "Incomplete deletion")
    return retained, excluded, leader


def summarize(panel, links, cfg, name, tables):
    keep, drop, leader = exclude_largest(panel, links)
    group = PANELS[name]
    tier = cfg["tier"][group]
    focus = (*TARGETS, "specialist_routed", "fused_no_delta", "fused_local")
    roc = curve(keep, cfg["caps"], models=focus)
    retained, removed = {}, {}
    for model in focus:
        t = tables[model][group][tier]
        retained[model] = outcome(keep, model, t)
        removed[model] = outcome(drop, model, t)
    wins = [all(roc["comparisons"][m][j]["both_feasible"]
                and roc["comparisons"][m][j]["deterministic_delta"] > 0 for m in REFERENCE)
            for j in range(len(cfg["caps"]))]
    return {"component_sha256": sha(leader), "removed_roots_sha256": sha(canonical(
                sorted(r["root"] for r, _ in drop))),
            "removed_n0": sum(not r["y"] for r, _ in drop), "removed_n1": sum(r["y"] for r, _ in drop),
            "remaining_n0": roc["n0"], "remaining_n1": roc["n1"], "caps": cfg["caps"],
            "matched_on_remainder": {k: s["points"] for k, s in roc["systems"].items()},
            "strict_gains_on_remainder": wins, "tier": tier,
            "fixed_on_remainder": retained, "fixed_on_excluded": removed}


def calculate():
    cfg = after_assessment()
    tables = verify_thresholds()
    result = signed(VALIDATION)
    rows = get_rows("report")
    links, source = component_ledger(rows)
    panels = cohorts(pairs(rows, "report", result["scores"]))
    detail = {k: summarize(panels[k], links, cfg, k, tables) for k in PRIMARY}
    for panel, d in detail.items():
        fixed = result["fixed"][panel][str(d["tier"])]
        for m, keep in d["fixed_on_remainder"].items():
            removed = d["fixed_on_excluded"][m]
            check(all(keep[k]+removed[k] == fixed[m]["original"][k] for k in ("tp", "fp", "n0", "n1")),
                  "Failure to conserve primary decisions")
    return {"analysis": "post_hoc_influence_only", "affects_selection": False,
            "rule": "delete all members of component with most positive roots, including negatives",
            "role": "val_select", "validation_sha256": sha_path(VALIDATION),
            "ledger": source, "panels": detail, "release": False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    checking = cli.parse_args().check
    check(DEST.exists() == checking, "Wrong sensitivity stage")
    result = calculate()
    if checking:
        check(signed(DEST) == result, "Different influence results")
    else:
        save(DEST, result)
    print("post hoc", sha_path(DEST))
    for panel, stats in result["panels"].items():
        print(panel, stats["removed_n0"], stats["removed_n1"], stats["strict_gains_on_remainder"],
              {m: [v["tp"] for v in rec] for m, rec in stats["matched_on_remainder"].items()})
