"""Common-cohort adjudication after text-only exclusion, with the original model and cutoffs."""
from __future__ import annotations

from collections import Counter
import math

from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.ledger import commitments
from psxv2.metrics import paired_test

from .contest import (ARCHIVE, BASELINES, CAPS, LENGTH, MAIN, TRIALS, CONTROL, check_selection,
                      panels, qualification, ranking, select)
from .evidence import load
from .operating import cutoffs, evaluation
from .span import CODE, DEV, record, require
from .stacking import learned_both, parameters, score

QUARANTINE = DEV/"round3_quarantine.json"


def admission():
    lock = read(QUARANTINE)
    proof = lock["projection_proof"]
    require(lock["role"]=="val_select" and lock["fold_sha256"]==commitments()["val_select"]
            and lock["opening_audit"]==sha_path(DEV/"round3_alias_audit.json")
            and lock["code"] == sha_path(CODE/"quarantine.py")
            and lock["protocol"] == sha_path(CODE/"EXCLUSION.md")
            and not proof["source_intersections"] and not any(proof["intersections_after_filter"].values())
            and not any(lock["independent_retained_intersections"].values())
            and not any(any(r.values()) for r in lock["retained_other_intersections"].values()),
            "Unverified alternate-view exclusion")
    return lock


def clean_panels():
    lock = admission()
    exclude = set(lock["removed_roots"])
    extra = set(lock["sensitivity_component_exclusions"])
    require(exclude <= extra,"Bad sensitivity closure")
    records = load("report")
    kept = sorted({r["id"] for r in records if r["root"] not in exclude})
    dropped = sorted({r["id"] for r in records if r["root"] in exclude})
    require(sha(canonical(kept)) == lock["accepted_sha256"] and
            sha(canonical(dropped)) == lock["excluded_sha256"]
            and len(kept) == lock["accepted_count"] and len(dropped) == lock["excluded_count"],
            "Changed validation subset")
    roots = sorted({r["root"] for r in records if r["root"] not in exclude and "alt" in r})
    require(sha(canonical(roots)) == lock["retained_alias_root_sha256"],"Retained alternate drift")
    data = panels(records)
    def filter_out(removals):
        result = {p:[r for r in deck if r["root"] not in removals] for p,deck in data.items()}
        require([r["root"] for r in result["rag"]] == [r["root"] for r in result["boundary"]],
                "Unpaired RAG layouts")
        return result
    return data,filter_out(exclude),filter_out(extra)


def matched_detail(deck, k, reference, maps):
    """Count paired switch directions, using the deterministic point at each cap."""
    def point(key):
        clean = sorted((score(r,r["views"][0],maps,key) for r in deck if not r["y"]), reverse=True)
        positive = [score(r,r["views"][0],maps,key) for r in deck if r["y"]]
        return [[v > clean[math.floor(c*len(clean))] for v in positive] for c in CAPS]
    out = []
    for a,b in zip(point(k),point(reference),strict=True):
        out.append(paired_test(a,b))
    return out


def regrade():
    method = check_selection()["design"]
    maps,cuts = parameters(),cutoffs()
    full,clean,sensitivity = clean_panels()
    systems = (*BASELINES, CONTROL, *TRIALS)
    rank = {p:ranking(clean[p],systems,maps) for p in MAIN}
    gate = {k:qualification(rank,k,learned_both(maps,k)) for k in TRIALS}
    winner = select(gate)
    print("Original",method,"clean winner",winner,flush=True)
    present, secondary, bounds, detail, paired = {},{},{},{},{}
    for p, deck in clean.items():
        require(bool(deck),"Missing clean cohort")
        limit = rank[p]["min_tokens"] if p in MAIN else None
        present[p] = evaluation(deck,maps,cuts,method,limit)
        subset = sensitivity[p]
        counts = Counter(r["y"] for r in subset)
        secondary[p] = {"n0":counts[0],"n1":counts[1],"frozen":evaluation(subset,maps,cuts,method)}
        if counts[0] and counts[1]:
            secondary[p]["matched"] = ranking(subset,[ARCHIVE,method],maps)
        if p in MAIN:
            absent = Counter(r["y"] for r in full[p]) - Counter(r["y"] for r in deck)
            if not absent[0]:
                ours = rank[p]["points"][method]
                prior = rank[p]["points"][ARCHIVE]
                bounds[p] = {"omitted_benign":0,"omitted_positives":absent[1],
                    "matched_minimum_tp_gain":[a["tp"]-b["tp"]-absent[1] for a,b in zip(ours,prior,strict=True)],
                    "fixed_minimum_tp_gain":present[p][method]["tp"]-present[p][ARCHIVE]["tp"]-absent[1]}
            else:
                bounds[p] = {"omitted_benign":absent[0],"omitted_positives":absent[1]}
            paired[p] = {base:matched_detail(deck,method,base,maps) for base in (ARCHIVE, CONTROL)}
            changed = [r for r in deck if "alt" in r]
            detail[p] = {"positive":sum(r["y"] for r in changed),
                         "negative":sum(1-r["y"] for r in changed),
                         "events":dict(Counter(k for r in changed for k in r["alt"]["changes"])),
                         "frozen":evaluation(changed,maps,cuts,method,limit)}
        print(p, "n", (present[p][method]["n0"],present[p][method]["n1"]),
              "fixed (tp/fp)", {k:(v["tp"],v["fp"]) for k,v in present[p].items()},flush=True)
    for p in MAIN:
        print(p, "matched tp", {k:[a["tp"] for a in rank[p]["points"][k]]
                                  for k in (ARCHIVE,method,CONTROL)}, bounds[p],flush=True)
    data = {"chosen_before_calibration":method,"clean_winner":winner,
            "ranking":rank,"eligibility":gate,"frozen":present,"sensitivity":secondary,
            "matched_switches":paired, "full_denominator_bounds":bounds, "alternate":detail,
            "binding":{f:sha_path(DEV/f) for f in ("round3_quarantine.json","round3_selection.json",
                        "round3_thresholds.json","round3_operating.json","round3_report_proof.json")},
            "code":sha_path(CODE/"regrade.py")}
    print("Regrade",record("round3_clean.json",data),flush=True)


if __name__ == "__main__":
    regrade()
