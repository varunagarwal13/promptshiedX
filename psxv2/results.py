"""Apply frozen cutoffs to the already committed validation predictions."""
from __future__ import annotations

import math
from collections import defaultdict

from .analysis import (
    boundary_gate,
    cohorts,
    decisions,
    discordance,
    outcome,
    support,
)
from .artifacts import REPORTS, read, sha_path, write
from .freeze import method_id, selection
from .ledger import load_fold
from .observations import SYSTEMS, number
from .predict import locations, paired
from .protocol import GROUPS, quarantine, sign_local, verify_local
from .risk import Threshold

PANELS = {"direct": "D", "rag": "R", "boundary": "R", "pdf": "P", "html": "H",
          "replacement_intact": "R", "replacement_packet": "R"}


def load_thresholds(lock):
    record = verify_local(read(REPORTS / "calibration.json"))
    if (record["selection_sha256"] != sha_path(REPORTS / "selection.json")
            or record["alias"] != lock["alias"] or record["release"] or record["heldout"]
            or record["assumption_verified"] or record["evidence"] !=
            [sha_path(locations(record["alias"], "calib", x)[1]) for x in (False, True)]):
        raise ValueError("Unbound calibration receipt")
    results = {}
    for model in SYSTEMS:
        results[model] = {}
        for g in GROUPS:
            entries = {}
            for alpha in lock["tiers"]:
                t = Threshold(**record["thresholds"][model][g][str(alpha)])
                if (t.channel != g or t.alpha != alpha or t.model_sha256 != method_id(model, lock)
                        or t.fold_sha256 != lock["manifests"]["calib"] or t.n <= 0
                        or t.delta != lock["delta"] / lock["cells"]
                        or (t.hex_value and (not math.isfinite(number(t.hex_value))
                                             or t.upper_at_k > alpha or t.observed_above > t.k))):
                    raise ValueError("Mismatched order statistic")
                entries[alpha] = t
            results[model][g] = entries
    return results


def diagnostics(panel, thresholds):
    groups = {k: defaultdict(list) for k in ("source", "length", "opportunities", "positive_style")}
    for row, item in panel:
        groups["source"]["+".join(row["sources"])].append((row, item))
        tokens = item["views"][0].get("tokens", 0)
        length = ("failure" if not tokens else "1-64" if tokens <= 64 else
                  "65-128" if tokens <= 128 else "129-192" if tokens <= 192 else "193+")
        groups["length"][length].append((row, item))
        count = sum(item["views"][0].get("counts", {}).values())
        key = str(count) if count <= 5 else "6+"
        groups["opportunities"][key].append((row, item))
        if row["y"]:
            style = row["provenance"][-1]["style"] or "unspecified"
            groups["positive_style"][style].append((row, item))
    data = {}
    for facet, levels in groups.items():
        data[facet] = {}
        for level, joined in levels.items():
            stats = {}
            for m, t in thresholds.items():
                neg, pos = decisions(joined, m, t)
                stats[m] = {"n0": len(neg), "n1": len(pos), "fp": sum(neg), "tp": sum(pos)}
            data[facet][level] = stats
    return data


def apply(panels, lock, thresholds):
    out, details, tests = {}, {}, {}
    for name, cohort in panels.items():
        g = PANELS[name]
        out[name] = {}
        for tier in lock["tiers"]:
            group = {m: thresholds[m][g][tier] for m in SYSTEMS}
            out[name][str(tier)] = {m: {"original": outcome(cohort, m, t),
                                         "worst": outcome(cohort, m, t, worst=True)}
                                    for m, t in group.items()}
            if tier == lock["primary"]:
                details[name] = diagnostics(cohort, group)
                tests[name] = discordance(cohort, group)
    return out, details, tests


def evaluate():
    lock = selection()
    alias = lock["alias"]
    bench = lock["bench"]
    thresholds = load_thresholds(lock)
    path = REPORTS / "runs" / alias / "ranking.json"
    ranking = verify_local(read(path))
    if (ranking["prediction_receipts"] != [sha_path(locations(alias, "val_select", x)[1])
                                            for x in (False, True)]
            or sha_path(path) != next(r["ranking"] for r in lock["attempts"] if r["alias"] == alias)):
        raise RuntimeError("Changed validation panel")
    rows = load_fold("val_select", purpose="validation")
    panels = cohorts(paired(alias, "val_select", rows))
    metrics, stratified, tests = apply(panels, lock, thresholds)
    tier = str(lock["primary"])
    d = metrics["direct"][tier]["normalized"]["original"]
    joint = metrics["boundary"][tier]["normalized"]["original"]
    local = metrics["boundary"][tier]["local"]["original"]
    direct_pass = bool(d["threshold_hex"] and d["n0"] >= bench["min_direct"]
                       and d["fpr"] < .01)
    boundary = boundary_gate(joint, local, bench)
    gates = {"direct": {"pass": direct_pass, "observed": d, "alpha": lock["primary"]},
             "rag_ranking": {"pass": ranking["pass"], "reasons": ranking["reasons"],
                             "contrasts": ranking["primary"]["comparisons"]},
             "boundary": {**boundary, "joint": joint, "local": local,
                          "support": support(panels["boundary"])},
             "development_only": True, "heldout_verified": False,
             "engineering_pass": bool(direct_pass and ranking["pass"] and boundary["pass"]),
             "confirmatory_pass": False, "phase3_authorized": False}
    info = {"thresholds_sha256": sha_path(REPORTS / "calibration.json"),
            "selection_sha256": sha_path(REPORTS / "selection.json"), "alias": alias,
            "calibration_role": "calib", "assessment_role": "val_select",
            "gates": gates, "metrics": metrics, "stratified": stratified, "paired_mcnemar": tests,
            "unit": "one retained public engineering root per panel",
            "intervals": "two-sided exact binomial iid sensitivity only",
            "release": False, "quarantine": quarantine()}
    print("Validation", write(REPORTS / "validation.json", sign_local(info)), gates)


if __name__ == "__main__":
    evaluate()
