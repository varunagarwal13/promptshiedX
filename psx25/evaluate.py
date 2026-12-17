"""Paired assessment after scores and thresholds have both been committed."""
from __future__ import annotations

import argparse
from collections import Counter

from psxv2.analysis import arrays, cohorts, curve, decisions, outcome
from psxv2.artifacts import LOCAL, REPORTS, canonical, sha, sha_path
from psxv2.clusters import resample
from psxv2.error_analysis import rank_sets
from psxv2.ledger import jsonlines
from psxv2.metrics import paired_roc_bootstrap, paired_test
from psxv2.observations import REFERENCE
from psxv2.protocol import quarantine

from .base import OUT, check, config, get_rows, save, signed
from .calibrate import CUTOFFS, VERIFIED, verify_thresholds
from .freeze import FROZEN
from .fusion import METHODS, TARGETS
from .gate import PANELS, PRIMARY, gate
from .scored import evidence, pairs, score_file

VALIDATION = OUT / "validation.json"
REPLAY = OUT / "validation_repeat.json"
ARCHIVE = REPORTS / "runs" / "modern"
REPORT_ORDER = (*TARGETS, *(k for k in METHODS if k not in TARGETS))


def component_ledger(rows):
    receipt = signed(ARCHIVE / "clusters.json")
    path = LOCAL / "runs" / "modern" / "components.jsonl"
    check(receipt["val_manifest"] == config()["manifests"]["val_select"]
          and receipt["ranking"] == sha_path(ARCHIVE / "ranking.json")
          and receipt["cluster_ledger"]["sha256"] == sha_path(path), "Component ledger changed")
    links = {v["root"]: v["component"] for v in jsonlines(path)}
    check(len(links) == receipt["cluster_ledger"]["count"] and set(links) == {r["root"] for r in rows},
          "Component coverage")
    return links, receipt["cluster_ledger"]


def alias_for_cluster(panel, primary):
    # The archived resampler calls the compared method "normalized".
    # Give it the new score as that key without changing any observations.
    for row, item in panel:
        view = item["views"][0]
        values = {**view["scores"], "normalized": view["scores"][primary]}
        yield row, {"views": [{"scores": values}]}


def curve_with_uncertainty(panel, links, cfg):
    reps, seed, caps = cfg["bootstrap"], cfg["bootstrap_seed"], cfg["caps"]
    result = curve(panel, caps, models=REPORT_ORDER)
    result["bootstrap_reps"] = reps
    result["seed"] = seed
    # Include the specialist with the same reading views as a resource-matched diagnostic.
    values, ids = arrays(panel, (*TARGETS, "specialist_routed", "fused_no_delta"))
    check(ids == result["root_order_sha256"], "Bootstrap order")
    result["paired_bootstrap"] = paired_roc_bootstrap(values, caps, replications=reps, seed=seed)
    result["cluster_sensitivity"] = {
        method: resample(list(alias_for_cluster(panel, method)), links, caps, reps, seed=seed)
        for method in ("fused", "solo")}
    return result


def compare_old(ranking, metrics):
    old = signed(ARCHIVE / "ranking.json")
    stats = signed(REPORTS / "validation.json")
    check(stats["alias"] == "modern" and old["alias"] == "modern"
          and old["manifests"] == config()["manifests"], "Wrong historical comparison")
    for panel, attr in zip(PRIMARY, ("primary", "packet", "direct_diagnostic"), strict=True):
        baseline = old[attr]
        check(ranking[panel]["root_order_sha256"] == baseline["root_order_sha256"]
              and all(ranking[panel]["systems"][m] == baseline["systems"][m] for m in REFERENCE),
              "ProtectAI matched results changed")
    for name, tiers in metrics.items():
        for tier, systems in tiers.items():
            for m in REFERENCE:
                check(systems[m] == stats["metrics"][name][tier][m], "Fixed comparator drift")


def fixed_results(panels, tables, cfg):
    metrics, paired = {}, {}
    for name, panel in panels.items():
        g = PANELS[name]
        metrics[name] = {}
        for tier in cfg["tiers"]:
            records = {}
            for k in METHODS:
                threshold = tables[k][g][tier]
                records[k] = {"original": outcome(panel, k, threshold),
                              "worst": outcome(panel, k, threshold, worst=True)}
            metrics[name][str(tier)] = records
        if name in PRIMARY:
            masks = {m: decisions(panel, m, tables[m][g][cfg["tier"][g]]) for m in METHODS}
            paired[name] = {}
            for k, (neg, pos) in masks.items():
                if k != "fused":
                    paired[name][k] = {"clean_flags": paired_test(masks["fused"][0], neg),
                                       "attack_hits": paired_test(masks["fused"][1], pos)}
    # Twelve prespecified comparisons. Holm step-down controls this family under
    # arbitrary dependence provided each marginal test is valid.
    tests = [paired[name][k][side] for name in PRIMARY for k in REFERENCE
             for side in ("clean_flags", "attack_hits")]
    running = 0.
    for j, test in enumerate(sorted(tests, key=lambda item: item["p_exact"])):
        running = max(running, min(1., (len(tests)-j)*test["p_exact"]))
        test["p_holm12"] = running
    return metrics, paired


def rank_details(panel, caps, methods=TARGETS):
    detail = []
    for c in caps:
        observed = {m: rank_sets(panel, m, c) for m in methods}
        hits, fp, _ = observed["fused"]
        diff = {}
        for name, (other, wrong, _) in observed.items():
            if name == "fused" or hits is None or other is None:
                continue
            diff[name] = {"fused_only": len(hits-other), "reference_only": len(other-hits),
                          "both": len(hits & other), "shared_fp": len(fp & wrong)}
        detail.append({"cap": c, "paired": diff, "breakdown": {m: v[2] for m, v in observed.items()}})
    return detail


def match_controls(panels, tables, cfg):
    """Same-host controls are complementary and never enter the primary clean count."""
    results = {}
    for name, second in (("rag", "replacement_intact"), ("boundary", "replacement_packet")):
        cases = {r["root"]: (r, x) for r, x in panels[name] if r["y"]}
        control = {r["root"]: (r, x) for r, x in panels[second]}
        check(cases and cases.keys() == control.keys(), "Missing paired host")
        for root, (r, _) in cases.items():
            b, _ = control[root]
            check(r["host"] == b["host"] and r["document"] == b["document"]
                  and b["role"] == "replacement_control" and not b["y"], "Host mismatch")
        methods = {}
        for k in METHODS:
            cutoff = tables[k]["R"][cfg["tier"]["R"]]
            _, attack = decisions(list(cases.values()), k, cutoff)
            benign, _ = decisions([control[r] for r in cases], k, cutoff)
            joint = Counter(f"{int(a)}{int(b)}" for a, b in zip(attack, benign, strict=True))
            methods[k] = {"n": len(benign), "attack_only": joint["10"], "benign_only": joint["01"],
                          "both": joint["11"], "neither": joint["00"], "benign_fp": sum(benign),
                          "benign_fpr": sum(benign)/len(benign)}
        results[name] = {"methods": methods,
                         "roc": curve([*control.values(), *cases.values()], cfg["caps"],
                                      models=REPORT_ORDER)}
    return results


def assessment(repeat):
    cfg = config()
    tables = verify_thresholds()
    source = evidence("report")
    rows = get_rows("report")
    links, components = component_ledger(rows)
    stats = score_file(rows, "report", replay=repeat)
    panels = cohorts(pairs(rows, "report", stats))
    check(set(panels) == set(PANELS), "Panel omission")
    fixed, tests = fixed_results(panels, tables, cfg)
    rankings, failures = {}, {}
    for name in PRIMARY:
        print("paired bootstrap", name, cfg["bootstrap"], len(panels[name]), flush=True)
        rankings[name] = curve_with_uncertainty(panels[name], links, cfg)
        failures[name] = rank_details(panels[name], cfg["caps"])
    compare_old(rankings, fixed)
    controls = match_controls(panels, tables, cfg)
    check(source == evidence("report"), "Evidence changed")
    result = {"role": "val_select", "mode": "exploratory_validation_only",
              "freeze": sha_path(FROZEN), "thresholds": sha_path(CUTOFFS),
              "threshold_check": sha_path(VERIFIED), "evidence": source, "scores": stats,
              "rankings": rankings, "fixed": fixed, "paired_mcnemar": tests,
              "rank_breakdown": failures, "matched_hosts": controls,
              "component_ledger": components, "previous_controls_exact": True,
              "worst_packet": curve(panels["boundary"], cfg["caps"], models=REPORT_ORDER, worst=True),
              "unit": "one original root per panel", "iid_verified": False,
              "gates": gate(rankings, fixed, cfg), "quarantine": quarantine(), "release": False}
    return result


def run(repeat=False):
    check(VALIDATION.exists() == repeat and not REPLAY.exists(), "One assessment and one replay")
    result = assessment(repeat)
    if repeat:
        check(result == signed(VALIDATION), "Assessment replay mismatch")
        print("identical report", save(REPLAY, {"prior": sha_path(VALIDATION),
              "identical": True, "content": sha(canonical(result)), "release": False}))
    else:
        print("signed validation", save(VALIDATION, result))
    for name, estimates in result["rankings"].items():
        print(name, {k: [v.get("tp") for v in rec["points"]]
                     for k, rec in estimates["systems"].items()})
    print(result["gates"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--repeat", action="store_true")
    run(cli.parse_args().repeat)
