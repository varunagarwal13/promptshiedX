"""Descriptive whole-component bootstrap for within-fold template dependence.

The registered row bootstrap remains primary in this engineering study. The
links below do not establish user-level independence or repair sampling bias.
"""
from __future__ import annotations

import argparse
from collections import Counter

import numpy as np

from .analysis import cohorts, score
from .artifacts import LOCAL, REPORTS, read, sha, sha_path, write
from .ledger import ledger_path, load_fold, write_lines
from .observations import REFERENCE
from .predict import paired
from .protocol import config, sign_local, verify_local
from .screen import eight_digest, linked, parts, shingles, variants


def connected(rows):
    """Transitive closure by ancestor, normalized equality and any matching 8-gram."""
    representative, links = {}, {}

    def leader(k):
        p = representative.setdefault(k, k)
        while p != representative[p]:
            representative[p] = representative[representative[p]]
            p = representative[p]
        representative[k] = p
        return p

    def join(key, rid):
        earlier = links.setdefault(key, rid)
        if earlier != rid:
            a, b = leader(earlier), leader(rid)
            representative[max(a, b)] = min(a, b)

    for row in rows:
        rid = row["root"]
        leader(rid)
        for _, link in linked(row):
            join(("link", link), rid)
        for value in set(parts(row)):
            for v in variants(value):
                join(("view", sha(v)), rid)
                for word in shingles(v, "eight"):
                    join(eight_digest(word), rid)
    return {k: leader(k) for k in sorted(representative)}


def sizes(labels):
    c = Counter(labels)
    n = sum(c.values())
    return {"n": n, "components": len(c), "largest": max(c.values(), default=0),
            "largest_fraction": max(c.values())/n if n else None,
            "kish_count_if_perfect_intracluster_dependence": n**2/sum(v*v for v in c.values())
            if n else None}


def resample(panel, links, caps, reps, seed=20261217):
    """Resample components once across both classes and every compared system."""
    ordered = sorted({links[row["root"]] for row, _ in panel})
    label = np.asarray([r["y"] for r, _ in panel])
    codes = {name: i for i, name in enumerate(ordered)}
    groups = np.array([codes[links[r["root"]]] for r, _ in panel], dtype=np.int32)
    n = len(ordered)
    if n < 2 or len(set(label)) != 2:
        return {"reason": "insufficient_clusters_or_labels", "components": n}
    neg, pos = groups[label == 0], groups[label == 1]
    diagnostics = {"all": sizes(groups), "clean": sizes(neg), "attacks": sizes(pos),
                   "mixed_clusters": len(set(neg) & set(pos))}
    systems = ("normalized", *REFERENCE)
    inputs = {}
    for system in systems:
        arr = np.asarray([score(item, system, r["y"]) for r, item in panel])
        a, b = arr[label == 0], arr[label == 1]
        order = np.argsort(-a, kind="stable")
        inputs[system] = (a[order], neg[order], np.where(np.isfinite(b), b, -np.inf))
    rng = np.random.default_rng(seed)
    gaps = np.full((len(REFERENCE), len(caps), reps), np.nan)
    p = np.full(n, 1/n)
    absent = 0
    for j in range(0, reps, 64):
        stop = min(j + 64, reps)
        weights = rng.multinomial(n, p, size=stop-j).astype(np.int32)
        w_pos, w_neg = weights[:, pos], weights[:, neg]
        n0, n1 = w_neg.sum(axis=1), w_pos.sum(axis=1)
        missing = (n1 <= 0) | (n0 <= 0)
        absent += int(missing.sum())
        estimates = []
        for model in systems:
            sorted_neg, negative_codes, positive = inputs[model]
            prefix = np.cumsum(weights[:, negative_codes], axis=1, dtype=np.int32)
            result = []
            for c in caps:
                budget = n0 * int(round(1000000*c)) // 1000000
                next_index = (prefix > budget[:, None]).argmax(axis=1)
                bound = sorted_neg[next_index]
                hit = positive[None, :] > bound[:, None]
                sens = (hit*w_pos).sum(axis=1)/np.maximum(n1, 1)
                sens[missing | ~np.isfinite(bound)] = np.nan
                result.append(sens)
            estimates.append(np.asarray(result))
        for k in range(len(REFERENCE)):
            gaps[k, :, j:stop] = estimates[0] - estimates[k+1]
    differences = {}
    for k, model in enumerate(REFERENCE):
        entries = []
        for c, gap in zip(caps, gaps[k], strict=True):
            valid = gap[np.isfinite(gap)]
            entries.append({"cap": c, "usable": len(valid),
                            "delta95_usable_only": np.percentile(valid, [2.5, 97.5]).tolist()
                            if len(valid) else None,
                            "all_replicates_usable": len(valid) == reps})
        differences[model] = entries
    return {"diagnostics": diagnostics, "replications": reps, "seed": seed,
            "empty_label_draws": absent, "paired_deltas": differences,
            "independence_established": False}


def analyze(alias):
    prior = REPORTS / "runs" / alias / "ranking.json"
    if not prior.is_file():
        raise PermissionError("Freeze all predictions first")
    rows = load_fold("val_select", purpose="validation")
    links = connected(rows)
    audit = verify_local(read(REPORTS / "audit.json"))
    profile = audit["component_profile"]["val_select"]
    result = sizes(links.values())
    if result["components"] != profile["components"] or result["largest"] != profile["largest_roots"]:
        raise ValueError("Structural grouping disagrees with the audit")
    relation = write_lines(LOCAL / "runs" / alias / "components.jsonl",
                           ({"root": r, "component": c} for r, c in links.items()))
    panels = cohorts(paired(alias, "val_select", rows))
    diag = {k: {str(y): sizes(links[r["root"]] for r, _ in values if r["y"] == y)
                for y in (0, 1)} for k, values in panels.items()}
    cfg = config()
    comparison = resample(panels["rag"], links, cfg["roc_caps"], cfg["bench"]["paired_bootstrap"])
    info = {"alias": alias, "analysis": "engineering_sensitivity_only",
            "links": ["ancestry", "normalized", "any_8gram"], "uses_heldout": False,
            "affects_selection": False, "includes_all_semantic_relatives": False,
            "val_manifest": sha_path(ledger_path("val_select")), "ranking": sha_path(prior),
            "cluster_ledger": relation, "overall": result, "by_panel": diag, "rag": comparison}
    print("cluster sensitivity", diag["rag"], write(prior.with_name("clusters.json"), sign_local(info)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("alias", choices=("modern", "base", "small", "distil"))
    analyze(cli.parse_args().alias)
