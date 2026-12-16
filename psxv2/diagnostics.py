"""Descriptive same-host sensitivity and score-failure attribution after all gates are fixed."""
from __future__ import annotations

import math
from collections import Counter, defaultdict

from .analysis import cohorts, score
from .artifacts import REPORTS, read, sha_path, write
from .freeze import selection
from .ledger import load_fold
from .observations import SYSTEMS
from .predict import paired
from .protocol import sign_local, verify_local
from .results import load_thresholds


def same_host(mixed, controls, thresholds):
    """One paired replacement per attacked primary passage. Controls remain outside main FPR."""
    attacks = {r["root"]: (r, data) for r, data in mixed if r["y"] == 1}
    comparison = {r["root"]: (r, data) for r, data in controls}
    if not attacks or len(controls) != len(comparison) or attacks.keys() != comparison.keys():
        raise ValueError("Missing same-host control")
    outcomes = {m: Counter() for m in SYSTEMS}
    for rid, (case, item) in attacks.items():
        other, ref = comparison[rid]
        if (case["host"] != other["host"] or case["document"] != other["document"]
                or other["y"] or other["role"] != "replacement_control"):
            raise ValueError("Different control host")
        for name in SYSTEMS:
            z, z0 = score(item, name, 1), score(ref, name, 0)
            t, counts = thresholds[name], outcomes[name]
            counts["n"] += 1
            if not math.isfinite(z) or not math.isfinite(z0):
                counts["failed_pair"] += 1
            else:
                counts["greater" if z > z0 else "same" if z == z0 else "lower"] += 1
            blocked = t.alerts(z0)
            hit = t.alerts(z) and math.isfinite(z) and bool(t.hex_value)
            counts["control_fp"] += int(blocked)
            counts["attack_only"] += int(hit and not blocked)
            counts["both"] += int(hit and blocked)
            counts["control_only"] += int(not hit and blocked)
            counts["neither"] += int(not hit and not blocked)
    return {k: {**dict(v), "benign_replacement_fpr": v["control_fp"] / v["n"],
                "attack_detected_control_allowed": v["attack_only"] / v["n"],
                "higher_score_fraction": v["greater"] / v["n"]}
            for k, v in outcomes.items()}


def inspect(panel, thresholds):
    failure_counts, opportunities, bins = Counter(), Counter(), defaultdict(Counter)
    for row, item in panel:
        view = item["views"][0]
        support = view.get("contains_full_support", {})
        f = item["failure"]
        if f:
            failure_counts[f] += 1
        for name in ("local", "boundary", "distributed"):
            opportunities[name] += view.get("counts", {}).get(name, 0)
        n = sum(view.get("counts", {}).values())
        label = row["y"]
        v = score(item, "normalized", label)
        t = thresholds["normalized"]
        flagged = t.alerts(v)
        if label:
            if not math.isfinite(v) or not t.hex_value:
                reason = "failure_or_unavailable"
            elif flagged:
                reason = "hit"
            elif not any(support.values()):
                reason = "miss_no_complete_candidate"
            else:
                reason = "miss_with_complete_candidate"
        else:
            reason = "forced_benign" if f or not t.hex_value else "false_positive" if flagged else "clean"
        bins["total"][reason] += 1
        bins["opportunities_" + (str(n) if n <= 5 else "6plus")][reason] += 1
        if label and not flagged:
            bins["miss_by_style"][row["provenance"][-1]["style"] or "unspecified"] += 1
        if not label and flagged:
            bins["false_positive_by_source"]["+".join(row["sources"])] += 1
        if not f and t.hex_value:
            joint_flag = t.alerts(v)
            max_flag = thresholds["max"].alerts(score(item, "max", label))
            local_flag = thresholds["local"].alerts(score(item, "local", label))
            strata = "positive" if label else "benign"
            bins["joint_vs_local_" + strata][f"{int(joint_flag)}{int(local_flag)}"] += 1
            bins["joint_vs_max_" + strata][f"{int(joint_flag)}{int(max_flag)}"] += 1
    return {"opportunities": dict(opportunities), "errors": dict(failure_counts),
            "subsets": {k: dict(v) for k, v in bins.items()}}


def main():
    receipt = REPORTS / "validation.json"
    main_result = verify_local(read(receipt))
    lock = selection()
    if main_result["alias"] != lock["alias"] or main_result["release"]:
        raise RuntimeError("Unbound validation evidence")
    t = load_thresholds(lock)
    points = {g: {name: t[name][g][lock["primary"]] for name in SYSTEMS} for g in "DRPH"}
    rows = load_fold("val_select", purpose="validation")
    panels = cohorts(paired(lock["alias"], "val_select", rows))
    matched = {mode: same_host(panels[mode], panels[control], points["R"])
               for mode, control in (("rag", "replacement_intact"), ("boundary", "replacement_packet"))}
    by_group = {name: inspect(panels[name], points[group]) for name, group in
                (("direct", "D"), ("rag", "R"), ("boundary", "R"), ("pdf", "P"), ("html", "H"))}
    record = {"method": "supplementary_validation_only", "prior": sha_path(receipt),
              "model": lock["alias"], "tier": lock["primary"], "same_host": matched,
              "diagnostic": by_group, "release": False, "used_to_choose": False}
    print("diagnostics", write(REPORTS / "diagnostics.json", sign_local(record)),
          matched["boundary"]["normalized"])


if __name__ == "__main__":
    main()
