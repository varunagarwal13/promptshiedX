"""Fit the two routes on signed Mining only, with a within-Mining sensitivity check."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict

from psxv2.analysis import curve
from psxv2.artifacts import canonical, sha, sha_path
from psxv2.clusters import connected, sizes
from psxv2.ledger import write_lines
from psxv2.observations import REFERENCE

from .base import OUT, STORE, check, config, get_rows, modules, save, signed
from .fusion import (METHODS, PARAMS, ROUTES, SPEC, TrainingRow, coordinates, fit_model, recipe,
                     scores)
from .generate import INPUTS, aligned, proof
from .train import digest_lines

FIT_MAPS = OUT / "meta.json"
REPEAT_MAPS = OUT / "meta_repeat.json"
DESIGN = STORE / "features" / "mining_design.jsonl"


def context():
    return {"inputs": {part: proof("fusion", part) for part in INPUTS},
            "code": modules("fit", "fusion"), "spec": sha_path(SPEC),
            "fold_sha256": config()["manifests"]["val_fit"]}


def bound_maps():
    result = signed(FIT_MAPS)
    repeated = signed(REPEAT_MAPS)
    check(result["context"] == context() and result["fold"] == "val_fit"
          and repeated["prior"] == sha_path(FIT_MAPS) and repeated["identical"]
          and result["design"]["sha256"] == sha_path(DESIGN)
          and repeated["content"] == sha(canonical(result)), "Meta-scorer replay mismatch")
    return result


def component_index(c, spec):
    return int(sha(spec["component_salt"] + c), 16) % spec["component_folds"]


def materialize(rows, pairs, spec):
    """Multiple views are represented separately, weighted down to one root per route."""
    check(rows and all(r["fold"] == "val_fit" for r in rows), "Incorrect fit input")
    links = connected(rows)
    allowed = {r["id"]: (r["root"], r["y"], spec["routes"][r["g"]], links[r["root"]])
               for r in rows}
    check(len(allowed) == len(rows), "Repeated Mining row")
    dataset, records = defaultdict(list), []
    for r, sample in pairs:
        check(not sample["failure"] and r["fold"] == sample["fold"] == "val_fit"
              and r["id"] == sample["id"] and r["root"] == sample["root"]
              and r["row_sha256"] == sample["manifest_row"], "Unfit Mining case")
        route = spec["routes"][r["g"]]
        c = links[r["root"]]
        for j, view in enumerate(sample["views"]):
            x = coordinates(view, spec)
            data = TrainingRow(r["root"], r["id"], r["fold"], r["y"], route, x, c)
            dataset[route].append(data)
            records.append({"row": data.row, "root": data.root, "component": c,
                            "bin": component_index(c, spec), "manifest_row": sample["manifest_row"],
                            "fold": data.fold, "case": sample["case"], "layout": j, "route": route,
                            "label": data.label, "x": {k: float(v).hex() for k, v in x.items()}})
    check(set(allowed) == {v["row"] for v in records}, "Fit omissions")
    return links, allowed, dataset, records


def solve(dataset, allowed, spec):
    return {method: {route: fit_model(dataset[route], allowed, spec, method, route)
                     for route in ROUTES} for method in PARAMS}


def diagnostic(pairs, links, dataset, allowed, spec):
    """No hyperparameter optimization. The complete connected component stays in one bin."""
    partitions = {r: component_index(c, spec) for r, c in links.items()}
    fits, census = [], []
    for i in range(spec["component_folds"]):
        sub = {route: [r for r in dataset[route] if partitions[r.root] != i]
               for route in ROUTES}
        train = {r.component for group in sub.values() for r in group}
        other = {c for root, c in links.items() if partitions[root] == i}
        check(other and train.isdisjoint(other) and train | other == set(links.values()),
              "Cross-fitted component leakage")
        params = solve(sub, allowed, spec)
        census.append({"bin": i, "fit_components": len(train), "score_components": len(other),
                       "shared": len(train & other), "parameter_sha256": sha(canonical(params)),
                       "root_counts": {r: params["fused"][r]["roots"] for r in ROUTES}})
        fits.append(params)
    panels = defaultdict(list)
    for r, item in pairs:
        scored = scores(item, fits[partitions[r["root"]]], spec)
        name = {"D": "direct", "R": item["case"], "H": "html", "P": "pdf"}[r["g"]]
        panels[name].append((r, scored))
    results = {}
    for key, panel in panels.items():
        check(len({r["root"] for r, _ in panel}) == len(panel), "Repeated diagnostic root")
        results[key] = curve(panel, config()["caps"], models=("fused", "solo", *REFERENCE,
                             "solo_core", "fused_core", "specialist_routed", "fused_no_delta",
                             "solo_local", "fused_local"))
    return {"scope": "mining_only", "secondary_fit": False, "folds": census,
            "component_profile": sizes(links.values()), "panels": results}


def calculate(repeat):
    source, spec = context(), recipe()
    rows = get_rows("fusion")
    pairs = list(aligned(rows, "fusion"))
    links, allowed, dataset, records = materialize(rows, pairs, spec)
    maps = solve(dataset, allowed, spec)
    check(len(METHODS)*len(spec["routes"])*len(config()["tiers"]) <= config()["cells"],
          "Threshold family grew")
    other = diagnostic(pairs, links, dataset, allowed, spec)
    if repeat:
        evidence = digest_lines(records)
        check(sha_path(DESIGN) == evidence["sha256"], "Changed Mining coordinates")
    else:
        check(not DESIGN.exists(), "Design already exists")
        evidence = write_lines(DESIGN, records)
    check(source == context(), "Inputs changed during fitting")
    stats = {g: dict(Counter(v["label"] for v in records if v["route"] == g))
             for g in ROUTES}
    return {"context": source, "maps": maps, "design": evidence, "fold": "val_fit",
            "rows": len(rows), "roots": len(links), "cases": len(pairs),
            "layout_counts": {g: {str(k): n for k, n in units.items()} for g, units in stats.items()},
            "diagnostic": other, "uses_assessment_for_fit": False, "release": False}


def run(repeat=False):
    if not repeat:
        check(not FIT_MAPS.exists() and not (OUT / "freeze.json").exists(), "Fit already fixed")
    else:
        check(not REPEAT_MAPS.exists() and FIT_MAPS.exists(), "Replay stage")
    result = calculate(repeat)
    if repeat:
        check(result == signed(FIT_MAPS), "Different fitted scores")
        print("identical fit", save(REPEAT_MAPS, {"prior": sha_path(FIT_MAPS),
              "content": sha(canonical(result)), "identical": True, "release": False}))
    else:
        print("Mining-only fit", save(FIT_MAPS, result), result["design"])
    for key in ("intact", "packet", "direct"):
        panel = result["diagnostic"]["panels"][key]
        print(key, panel["n0"], panel["n1"],
              {k: [p.get("tp") for p in v["points"]] for k, v in panel["systems"].items()})


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--repeat", action="store_true")
    run(cli.parse_args().repeat)
