"""Post-lock descriptive transitions on the same development units. No text exports."""
from __future__ import annotations

import argparse
import math
from collections import Counter, defaultdict

from psxv2.analysis import cohorts, score
from psxv2.artifacts import REPORTS, sha_path
from psxv2.error_analysis import rank_sets
from psxv2.freeze import selection
from psxv2.observations import REFERENCE
from psxv2.predict import paired as archived
from psxv2.results import load_thresholds

from .audit import after_assessment
from .base import OUT, check, get_rows, save, signed
from .calibrate import verify_thresholds
from .evaluate import VALIDATION
from .fusion import METHODS
from .gate import PANELS, PRIMARY
from .scored import pairs

DESTINATION = OUT / "transitions.json"


def hit(item, name, y, t):
    z = score(item, name, y)
    return t.alerts(z) and (not y or (math.isfinite(z) and t.hex_value is not None))


def table(reference, current):
    if set(reference) != set(current):
        raise ValueError("Wrong comparison population")
    counts = Counter((int(reference[key]), int(current[key])) for key in reference)
    return {"n": len(reference), "prior_only": counts[1, 0], "current_only": counts[0, 1],
            "both": counts[1, 1], "neither": counts[0, 0]}


def highlights(metrics, name, fold, idx, cases):
    expected = metrics[name][str(fold)]
    for method, result in expected.items():
        reference = result["original"]
        check(reference["fp"] == sum(row[method] for row in cases[0].values())
              and reference["tp"] == sum(row[method] for row in cases[1].values())
              and reference["n0"] + reference["n1"] == len(idx),
              "Transition accounting differs from validation")


def detail(now, prior, name, thresholds, original, tier, metrics, tail):
    by_id = {r["id"]: x for r, x in prior}
    check(set(by_id) == {r["id"] for r, _ in now}
          and len(by_id) == len(prior) == len(now), "Off-panel pairing")
    cases = {0: {}, 1: {}}
    strata = defaultdict(Counter)
    for r, item in now:
        old = by_id[r["id"]]
        check(old["root"] == item["root"] and old["manifest_row"] == item["manifest_row"]
              and old["case"] == item["case"] and all(
              a.get("local_sha256") == b.get("local_sha256") for a, b in
              zip(old["views"], item["views"], strict=True)), "Layout or source changed")
        g, y = r["g"], r["y"]
        entry = {"v2": hit(old, "normalized", y, original[g][.005])}
        entry.update({m: hit(item, m, y, thresholds[m][g][tier]) for m in METHODS})
        cases[y][r["id"]] = entry
        if y:
            group = r["provenance"][-1]["style"] or "unspecified"
            scope = "attack_style_" + group
        else:
            scope = "benign_source_" + "+".join(r["sources"])
        levels = [scope]
        if name == "boundary" and y:
            local = old["views"][0].get("contains_full_support", {}).get("local")
            levels.append("full_local_support_" + str(local))
        for level in levels:
            strata[level].update({"count": 1, **{k: int(v) for k, v in entry.items()}})
    highlights(metrics, name, tier, by_id, cases)
    contrasts = {}
    for label, y in (("clean_flags", 0), ("attack_hits", 1)):
        masks = {k: {i: r[k] for i, r in cases[y].items()} for k in ("v2", *METHODS)}
        contrasts[label] = {m: table(other, masks["fused"]) for m, other in masks.items() if m != "fused"}
    selected = {}
    for group in (("benign_intact",) if name == "rag" else
                  ("miss_nearest", "miss_lowest") if name == "direct" else ()):
        y = int(name == "direct")
        keys = [r["id"] for r in tail["groups"][group]["entries"]]
        check(len(keys) == len(set(keys)) == 20 and all(i in cases[y] for i in keys),
              "Audit subset changed")
        selected[group] = {m: sum(cases[y][i][m] for i in keys) for m in ("v2", *METHODS)}
    return {"old_tier": .005, "tier": tier, "vs_fused": contrasts, "pre_fit_audit": selected,
            "by_stratum": {k: dict(v) for k, v in strata.items()}}


def paired_ranks(current, earlier, caps):
    output = []
    for cap in caps:
        estimates = {m: rank_sets(current, m, cap) for m in METHODS}
        estimates["v2"] = rank_sets(earlier, "normalized", cap)
        hits, fp, _ = estimates["fused"]
        result = {}
        for m, (known, flags, _) in estimates.items():
            if m == "fused":
                continue
            if hits is None or known is None:
                result[m] = {"feasible": False}
            else:
                result[m] = {"feasible": True, "fused_only": len(hits-known),
                             "other_only": len(known-hits), "both": len(hits & known),
                             "shared_fp": len(fp & flags), "other_tp": len(known)}
        output.append({"cap": cap, "paired": result})
    return output


def compare():
    cfg = after_assessment()
    thresholds, old = verify_thresholds(), load_thresholds(selection())["normalized"]
    result, tail = signed(VALIDATION), signed(OUT / "tail.json")
    rows = get_rows("report")
    data = cohorts(pairs(rows, "report", result["scores"]))
    prior = cohorts(archived("modern", "val_select", rows))
    locked, ranked = {}, {}
    for name in PRIMARY:
        tier = cfg["tier"][PANELS[name]]
        locked[name] = detail(data[name], prior[name], name, thresholds, old, tier, result["fixed"], tail)
        ranked[name] = paired_ranks(data[name], prior[name], cfg["caps"])
        for entry, v in zip(ranked[name], result["rank_breakdown"][name], strict=True):
            for m in REFERENCE:
                if entry["paired"][m]["feasible"]:
                    check(entry["paired"][m]["fused_only"] == v["paired"][m]["fused_only"],
                          "Different rank comparison")
    matched = detail(data["boundary"], prior["boundary"], "boundary", thresholds, old, .005,
                     result["fixed"], tail)
    return {"validation": sha_path(VALIDATION), "prior": sha_path(REPORTS / "validation.json"),
            "fixed": locked, "ranking": ranked, "packet_at_prior_tier": matched,
            "post_assessment_only": True, "affects_selection": False, "release": False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    check_only = cli.parse_args().check
    check(DESTINATION.exists() == check_only, "Diagnostic stage")
    observed = compare()
    if check_only:
        check(observed == signed(DESTINATION), "Changed transition totals")
    else:
        save(DESTINATION, observed)
    print("transition counts", sha_path(DESTINATION))
