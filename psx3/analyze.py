"""Compute all rankings from sealed ledgers. This process has no model interface."""
from __future__ import annotations

import json
import time
import numpy as np

from psxv2.artifacts import sha_path
from . import diagnostics as d
from .evidence import FINISH, check
from .fetch import OUT, require
from .metrics import (CAPS, METRICS, Ordered, bootstrap, comparison, holm, interval, seed)
from .panels import (MAIN, OURS, WIDE, controls, load, settings)
from .transport import output, save_rows, rows


def points(order):
    a, flags = order.point(masks=True)
    return a, flags


def statistic(point, key):
    return point["matched"][key[1:]]["recall"] if key[0] == "r" and key != "recall" else point[key]


def evaluate(data, total, boot_seed, perm_seed, *, detailed=True):
    scores = data.main()
    orders = {name: Ordered(data.y, values) for name, values in scores.items()}
    estimates, alerts = {}, {}
    for k, rule in orders.items():
        estimates[k], alerts[k] = points(rule)
    family = "R_layout" if data.name in ("Intact", "Split") else data.name.removesuffix("_aux")
    sims = bootstrap(data.y, data.c, orders, total, seed(boot_seed, family))
    for name, point in estimates.items():
        point["ci"] = {key: interval(sims[name][:, j]) for j, key in enumerate(METRICS)}
    tests, deltas = [], []
    for method in OURS:
        for ref in (*controls(data.name), *(("solo",) if method == "fused" else ())):
            for j, endpoint in enumerate(METRICS):
                a = statistic(estimates[method], endpoint)
                b = statistic(estimates[ref], endpoint)
                if a is None or b is None:
                    continue
                change = {"panel": data.name, "method": method, "reference": ref, "metric": endpoint,
                          "ours": a, "control": b, "delta": a-b,
                          "ci": interval(sims[method][:, j]-sims[ref][:, j])}
                deltas.append(change)
                if endpoint in ("auroc", "auprc") or ref == "solo":
                    continue
                secondary = data.name not in MAIN or data.name == "Field"
                target = data.y if endpoint != "fpr" else ~data.y
                fixed = endpoint in ("recall", "fpr")
                key = "op" if fixed else endpoint
                correct = data.y[target]
                test = comparison(alerts[method][key][target] == correct, alerts[ref][key][target] == correct,
                                  data.c[target], total, seed(perm_seed, "|".join(
                                      (data.name, method, ref, endpoint))))
                tests.append({**change, **test,
                              "family": "supplemental" if secondary else
                              "frozen" if fixed else "empirical_caps"})
    drops, slices = d.slices(data, scores) if detailed and data.name != "Authority" else ([], [])
    record = {"name": data.name, "clusters": len(set(data.c)),
              "n_attack": int(data.y.sum()), "n_benign": int((~data.y).sum()),
              "methods": estimates, "drop_groups": drops, "paired_differences": deltas,
              "bootstrap_draws": total, "bootstrap_seed_key": family}
    if detailed:
        # A shared-scoreable diagnostic cannot replace charged parser failures.
        ok = np.logical_and.reduce([np.isfinite(s.risk) for s in scores.values()])
        if not ok.all() and ok.any() and data.name != "Authority":
            from .panels import Panel
            keep = np.flatnonzero(ok)
            restricted = Panel(data.name, [data.gold[i] for i in keep], [data.outputs[i] for i in keep])
            secondary, _, _ = evaluate(restricted, total, boot_seed, perm_seed, detailed=False)
            record["common_success"] = secondary
        record.update({"twins": d.twins(data, scores), "localization": d.localization(data),
                       "calibration": d.calibration(data),
                       "contrasts": d.contrasts(data) if data.name != "Authority" else [],
                       "authority": d.authority(data, scores) if data.name == "Authority" else {}})
    return record, tests, slices


def run_panel(name, folder):
    start = time.perf_counter()
    cfg = settings()
    require(cfg["caps_per_10000"] == list(CAPS) and cfg["draws"] == 10000, "Registration changed")
    data = load(name)
    result, tests, slices = evaluate(data, cfg["draws"], cfg["bootstrap_seed"], cfg["permutation_seed"])
    res = save_rows(folder/"strata"/(name+".jsonl.gz"), slices)
    result.update({"strata": res, "ledgers": sha_path(FINISH)})
    save_rows(folder/"analysis"/(name+".jsonl.gz"), [result, tests])
    print("Statistics", name, len(slices), "strata cells", len(tests), "tests",
          round(time.perf_counter()-start, 2), "s", flush=True)


def assemble(folder, verification):
    panels, all_tests = {}, []
    for name in WIDE:
        record, tests = rows(folder/"analysis"/(name+".jsonl.gz"))
        require(record["ledgers"] == verification["ledger"]
                and record["name"] == name and record["bootstrap_draws"] == 10000
                and record["strata"]["sha256"] == sha_path(folder/"strata"/(name+".jsonl.gz")),
                "Statistics mismatch")
        panels[name] = record
        all_tests.extend(tests)
    families = {}
    for family in ("frozen", "empirical_caps", "supplemental"):
        tests = [r for r in all_tests if r["family"] == family]
        families[family] = len(tests)
        for field in ("permutation", "mcnemar"):
            holm(tests, field)
    doc = {"schema": 3, "evidence": verification, "panels": panels, "paired_tests": all_tests,
           "holm_families": families, "caps_per_10000": list(CAPS), "phase4": False,
           "independent": False, "threshold_fit": False, "metric_units": "fractions",
           "pr_integral": "average_precision", "ci": "component percentile 95%, [lo,hi,valid draws]"}
    content = (json.dumps(doc, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n").encode()
    with output(folder/"metrics_summary.json") as stream:
        stream.write(content)
    print("Summary", sha_path(folder/"metrics_summary.json"), families, flush=True)
    return doc


def run(folder=OUT):
    verification = check()
    for name in WIDE:
        run_panel(name, folder)
    return assemble(folder, verification)


if __name__ == "__main__":
    run()
