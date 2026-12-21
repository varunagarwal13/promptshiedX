"""Prespecified root-maximum calibration, and a separate frozen dev_val comparison."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict

from psx25.base import OUT, get_rows, signed
from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.ledger import commitments
from psxv2.metrics import paired_test, rates
from psxv2.risk import RootScore, fit

from .contest import ARCHIVE, BASELINES, MAIN, check_selection, panels
from .evidence import load
from .span import CODE, DEV, record, require
from .stacking import CONTROL, parameters, score

THRESHOLDS = DEV / "round3_thresholds.json"


def calibrate():
    selection = check_selection()
    method = selection["design"]
    maps = parameters()
    rows = load("threshold")
    expected = {r["id"]:(r["root"],r["g"],r["row_sha256"]) for r in get_rows("threshold")}
    require(len(rows) == len(expected) == 48000 and set(expected) == {r["id"] for r in rows}
            and len({r["root"] for r in rows}) == 48000, "Wrong calibration census")
    forbidden = {r["root"] for role in ("gradient","fusion","report") for r in get_rows(role)}
    model_sha = sha_path(DEV/"round3_selection.json")
    points = {}
    # One selected model plus the prespecified archive-only normalization control.
    # Both consume the same disjoint benign fold and only their registered tier.
    for system in (method,CONTROL):
        groups = defaultdict(list)
        for r in rows:
            require(r["fold"] == "calib" and r["y"] == 0 and
                    expected[r["id"]] == (r["root"],r["g"],r["row_sha256"]), "Unbound root")
            values = tuple(score(r,view,maps,system) for view in r["views"])
            groups[r["g"]].append(RootScore(r["root"],r["g"],r["fold"],r["y"],values))
        require(Counter(r["g"] for r in rows) == {g:12000 for g in selection["tiers"]},
                "Invalid tier group")
        points[system] = {}
        for g, alpha in selection["tiers"].items():
            root_scores = groups[g]
            binding = sha(canonical([model_sha,system]))
            point = fit(root_scores,g,binding,commitments()["calib"],alphas=(alpha,),
                        family_delta=selection["family_delta"],cells=selection["cells"],
                        forbidden_roots=forbidden)[alpha]
            require(point.hex_value is not None and point.observed_above <= point.k and
                    point.k == (3 if g=="R" else 41), "Calibration unavailable")
            points[system][g] = {**point.record(),
                "root_maxima":sha(canonical([[r.root,r.worst().hex()] for r in root_scores])),
                "layouts":sum(len(r.views) for r in root_scores)}
    digest = record(THRESHOLDS.name, {"selection":model_sha,
        "evidence":sha_path(DEV/"round3_threshold_proof.json"),"method":method,
        "calibration_code":sha_path(CODE/"operating.py"),"thresholds":points,
        "noncalibration_root_count":len(forbidden), "noncalibration_intersection":0,
        "decision_cells":selection["cells"], "family_delta":selection["family_delta"],
        "use":"pre-freeze development only"})
    print("Development calibration",digest,flush=True)
    for k,values in points.items():
        print(k,{g:(v["k"],v["observed_above"],v["hex_value"]) for g,v in values.items()},flush=True)


def cutoffs():
    selection = check_selection()
    lock = read(THRESHOLDS)
    require(lock["selection"] == sha_path(DEV/"round3_selection.json")
            and lock["evidence"] == sha_path(DEV/"round3_threshold_proof.json")
            and lock["calibration_code"] == sha_path(CODE/"operating.py")
            and lock["method"] == selection["design"], "Policy binding changed")
    original = signed(OUT/"thresholds.json")["thresholds"]
    result = {m:{g:float.fromhex(original[m.removeprefix("v3_")][g][str(a)]["hex_value"])
                 for g,a in selection["tiers"].items()} for m in BASELINES}
    for m,table in lock["thresholds"].items():
        result[m] = {g:float.fromhex(t["hex_value"]) for g,t in table.items()}
    return result


def evaluation(deck, maps, cuts, method, upper=None):
    output, flags = {}, {}
    for k, tiers in cuts.items():
        yes, no, long_fp = [], [], 0
        for row in deck:
            view = row["views"][0]
            flag = score(row,view,maps,k) > tiers[row["g"]]
            if row["y"]:
                yes.append(flag)
            else:
                no.append(flag)
                if upper is not None and view["length"] >= upper:
                    long_fp += int(flag)
        flags[k] = (no,yes)
        output[k] = {**rates(no,yes),"long_fp":long_fp if upper is not None else None,
                     "decision_sha256":sha(canonical([no,yes]))}
    for k in cuts:
        if k != method:
            output[k]["candidate_vs_this"] = {
                "alerts_benign":paired_test(flags[method][0],flags[k][0]),
                "detections":paired_test(flags[method][1],flags[k][1])}
    return output


def frozen():
    method = check_selection()["design"]
    maps, cuts = parameters(), cutoffs()
    data = panels(load("report"))
    comparison = read(DEV/"round3_competition.json")["panels"]
    prior = read(DEV/"ablation.json")["panels"]
    tables, detail = {}, {}
    for p, deck in data.items():
        limit = comparison[p]["min_tokens"] if p in MAIN else None
        tables[p] = evaluation(deck,maps,cuts,method,limit)
        for base in BASELINES:
            old = prior[p]["archived_fixed"][base]
            require(all(old[k] == tables[p][base][k] for k in ("n0","n1","tp","fp","fpr","recall")),
                    "Unmatched archived operating point")
        print(p, {k:(v["tp"],v["fp"],v["long_fp"]) for k,v in tables[p].items()},flush=True)
        if p in MAIN:
            changed = [r for r in deck if "alt" in r]
            events = Counter(key for r in changed for key in r["alt"]["changes"])
            detail[p] = {"positive_variants":sum(r["y"] for r in changed),
                         "negative_variants":sum(1-r["y"] for r in changed), "events":dict(events)}
            if changed:
                detail[p]["conditional"] = evaluation(changed,maps,cuts,method,limit)
    print("Operating",record("round3_operating.json",{
        "method":method, "dev_val":sha_path(DEV/"round3_report_proof.json"),
        "v4_thresholds":sha_path(THRESHOLDS),"v3_thresholds":sha_path(OUT/"thresholds.json"),
        "panels":tables, "alternate_reading":detail,
        "cutoffs":{k:{g:v.hex() for g,v in tier.items()} for k,tier in cuts.items()},
    }))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action",choices=("calibrate","assess"))
    (calibrate if parser.parse_args().action == "calibrate" else frozen)()
