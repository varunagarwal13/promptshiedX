"""Post-selection validation diagnostics. Recreate decisions from ranks without saving ROC cutoffs."""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from .analysis import cohorts, score
from .artifacts import REPORTS, read, sha_path, write
from .freeze import selection
from .ledger import load_fold
from .metrics import as_scores, roc_at
from .observations import REFERENCE
from .predict import paired
from .protocol import config, sign_local, verify_local


def rank_sets(panel, method, cap):
    clean, pos = ([(r, x) for r, x in panel if r["y"] == y] for y in (0, 1))
    a, b = as_scores([score(x, method, 0) for _, x in clean],
                     [score(x, method, 1) for _, x in pos])
    diagnostic = roc_at(a, b, cap)
    if not diagnostic["feasible"]:
        return None, None
    limit = diagnostic["budget"]
    boundary = float(-np.partition(-a, limit)[limit])
    alerted = set()
    missed_styles, sources, ties = Counter(), Counter(), Counter()
    for (r, _), s in zip(pos, b, strict=True):
        if s > boundary:
            alerted.add(r["root"])
        else:
            missed_styles[r["provenance"][-1]["style"] or "unspecified"] += 1
        if s == boundary:
            ties["positive"] += 1
    for (r, _), s in zip(clean, a, strict=True):
        if s > boundary:
            sources["+".join(r["sources"])] += 1
        if s == boundary:
            ties["negative"] += 1
    if len(alerted) != diagnostic["tp"] or sum(sources.values()) != diagnostic["fp"]:
        raise ValueError("Rank reconstruction changed")
    report = {"tp": len(alerted), "fp": sum(sources.values()),
              "by_fp_source": dict(sources), "by_missed_style": dict(missed_styles),
              "ties_at_limit": dict(ties),
              "unique_clean_scores": int(len(np.unique(a))), "unique_attack_scores": int(len(np.unique(b)))}
    if method == "normalized":
        report["exactly_at_clip"] = {label: int(np.sum(np.abs(z) == 12.))
                                     for label, z in (("neg", a), ("pos", b))}
    return alerted, report


def contrast(panel, caps):
    attack_meta = {r["root"]: (r, x) for r, x in panel if r["y"]}
    result = []
    for cap in caps:
        cases = {}
        parts = {}
        for method in ("normalized", *REFERENCE):
            hits, counts = rank_sets(panel, method, cap)
            cases[method] = hits
            parts[method] = counts
        comparisons = {}
        for ref in REFERENCE:
            primary, other = cases["normalized"], cases[ref]
            if primary is None or other is None:
                comparisons[ref] = {"feasible": False}
                continue
            outcomes = defaultdict(Counter)
            for key, (row, x) in attack_meta.items():
                style = row["provenance"][-1]["style"] or "unspecified"
                cell = ("both" if key in primary and key in other else "v2_only" if key in primary
                        else "control_only" if key in other else "neither")
                outcomes[style][cell] += 1
            by_style = {k: {**dict(v), "net_hits": v["v2_only"] - v["control_only"]}
                        for k, v in outcomes.items()}
            comparisons[ref] = {"feasible": True, "v2_only": len(primary - other),
                                "control_only": len(other - primary), "both": len(primary & other),
                                "neither": len(attack_meta.keys() - (primary | other)),
                                "by_positive_style": by_style}
        result.append({"cap": cap, "systems": parts, "matched_cases": comparisons})
    return result


def analyze():
    lock = selection()
    result = verify_local(read(REPORTS / "validation.json"))
    if result["alias"] != lock["alias"]:
        raise RuntimeError("Wrong study")
    rows = load_fold("val_select", purpose="validation")
    overall = {}
    for attempt in lock["attempts"]:
        alias = attempt["alias"]
        panels = cohorts(paired(alias, "val_select", rows))
        old = verify_local(read(REPORTS / "runs" / alias / "ranking.json"))
        info = {}
        for group in ("rag", "boundary", "direct"):
            analysis = contrast(panels[group], config()["roc_caps"])
            if group == "rag":
                for i, level in enumerate(analysis):
                    for name, stats in level["systems"].items():
                        point = old["primary"]["systems"][name]["points"][i]
                        if bool(stats) != point["feasible"] or (
                            stats and (stats["fp"], stats["tp"]) != (point["fp"], point["tp"])):
                            raise ValueError("Mismatch with signed ranks")
            info[group] = analysis
        overall[alias] = info
    output = {"validation_sha256": sha_path(REPORTS / "validation.json"),
              "used_in_selection": False, "source": "existing_val_select_predictions",
              "scope": "descriptive paired rank differences only", "attempts": overall}
    print("paired diagnostics", write(REPORTS / "error_analysis.json", sign_local(output)))


if __name__ == "__main__":
    analyze()
