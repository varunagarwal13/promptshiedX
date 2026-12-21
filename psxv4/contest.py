"""Model selection on dev_val. Threshold fitting is a separate operation after this lock."""
from __future__ import annotations

from collections import Counter
import numpy as np

from psx25.base import get_rows
from psxv2.analysis import cohorts
from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.metrics import roc_at
from psxv2.observations import REFERENCE

from .evidence import load
from .span import CODE, DEV, REG, record, require
from .stacking import CONTROL, TRIALS, learned_both, parameters, score

CAPS = (.001,.005,.01)
ARCHIVE = "v3_fused"
BASELINES = (ARCHIVE,*REFERENCE)
MAIN = ("direct","rag","boundary","pdf","html")
LENGTH = ("direct","rag","boundary")
TARGET = ("direct","boundary")
N = {"direct":(4966,836), "rag":(6000,836), "boundary":(6000,836),
     "pdf":(64,60), "html":(64,60)}


def panels(rows):
    # Document identity is only for the original host-disjointness assertion.
    # Keep that metadata out of the model's input and logits ledger.
    source = {r["id"]:r for r in get_rows("report")}
    require(set(source) == {r["id"] for r in rows} and all(
        all(source[r["id"]][k] == r[k] for k in ("g","root","row_sha256","y","role","fold"))
        for r in rows), "Validation membership or labels changed")
    result = cohorts(({**r, "document":source[r["id"]]["document"]}, {"case":r["case"]}) for r in rows)
    out = {name:[r for r,_ in panel] for name,panel in result.items()}
    for name,(n0,n1) in N.items():
        require(Counter(r["y"] for r in out[name]) == {0:n0,1:n1}, f"Changed {name} panel")
    for name in ("replacement_intact","replacement_packet"):
        require(len(out[name]) == 836 and not any(r["y"] for r in out[name]), "Missing replacements")
    return out


def ranking(panel, models, maps):
    clean = [r for r in panel if not r["y"]]
    attacked = [r for r in panel if r["y"]]
    lengths = np.asarray([r["views"][0]["length"] for r in clean])
    quartile = int(np.quantile(lengths, .75, method="higher"))
    upper = lengths >= quartile
    def measure(model):
        def values(part):
            return np.asarray([score(r,r["views"][0],maps,model) for r in part],dtype=np.float64)
        neg, pos = values(clean), values(attacked)
        points = []
        for cap in CAPS:
            point = roc_at(neg,pos,cap)
            require(point["feasible"],"Infeasible validation cap")
            bound = np.sort(neg)[::-1][point["budget"]]
            long_fp = int(((neg > bound) & upper).sum())
            points.append({**point, "long_fp":long_fp})
        return points
    return {"n0":len(clean),"n1":len(attacked), "min_tokens":quartile, "long_n":int(sum(upper)),
            "points":{k:measure(k) for k in models}}


def qualification(metrics, name, trained):
    def deltas(key, p):
        points = metrics[p]["points"]
        return [a[key]-b[key] for a,b in zip(points[name], points[ARCHIVE], strict=True)]
    tp = {p:deltas("tp",p) for p in MAIN}
    fp = {p:deltas("long_fp",p) for p in LENGTH}
    checks = {"learned_both":trained,
              "all_matched_nondecreasing":all(min(arr)>=0 for arr in tp.values()),
              "direct_gain":max(tp["direct"])>0, "split_gain":max(tp["boundary"])>0,
              "no_extra_long_fp":all(max(arr)<=0 for arr in fp.values())}
    return {"tp_delta":tp, "long_fp_delta":fp, "checks":checks, "pass":all(checks.values()),
            "minimum_target_gain":min(min(tp[p]) for p in TARGET),
            "summed_gain":sum(sum(tp[p]) for p in LENGTH)}


def select(trials):
    order = sorted((k for k in trials if trials[k]["pass"]),
                   key=lambda k:(-trials[k]["minimum_target_gain"],-trials[k]["summed_gain"],k))
    return order[0] if order else None


def dependencies():
    return {"artifacts":{k:sha_path(DEV / k) for k in
                         ("round3_report_proof.json","round3_maps.json","round3_fit.json",
                          "round3_fusion_proof.json","ablation.json")},
            "code":{k:sha_path(CODE/k) for k in ("span.py","stacking.py","contest.py",
                                                "normalizer.py","evidence.py")},
            "protocol":sha_path(REG)}


def compare():
    maps = parameters()
    rows = load("report")
    decks = panels(rows)
    methods = (*BASELINES,CONTROL,*TRIALS)
    data = {p:ranking(decks[p],methods,maps) for p in MAIN}
    prior = read(DEV/"ablation.json")["panels"]
    for p in MAIN:
        for k in BASELINES:
            require(data[p]["points"][k] ==
                    [{**a,"long_fp":b} for a,b in zip(prior[p]["matched"][k],
                     prior[p]["upper_quartile"]["fp_at_cap"][k],strict=True)],
                    f"Unreproduced comparator {p} {k}")
    checks = {k:qualification(data,k,learned_both(maps,k)) for k in TRIALS}
    digest = record("round3_competition.json", {"panels":data,"candidates":checks,
                                              "development_only":True, "caps":list(CAPS)})
    chosen = select(checks)
    for k in methods:
        def row(p, metric):
            return "/".join(str(v[metric]) for v in data[p]["points"][k])
        print(k, "D",row("direct","tp"),"R",row("rag","tp"),"Split",row("boundary","tp"),
              "PDF",row("pdf","tp"),"HTML",row("html","tp"),"long",
              *(row(p,"long_fp") for p in LENGTH),checks.get(k,{}).get("pass","reference"))
    lock = {"design":chosen, "competition":digest,"dependencies":dependencies(),
            "tiers":{"D":.005,"R":.001,"P":.005,"H":.005}, "cells":8,"family_delta":.05,
            "developer_selection_only":True,"deployment_authorized":False}
    print("Selected",chosen,record("round3_selection.json",lock),flush=True)


def check_selection():
    selection = read(DEV/"round3_selection.json")
    study = read(DEV/"round3_competition.json")
    require(selection["design"] in TRIALS and selection["competition"] == sha(canonical(study)+b"\n")
            and selection["dependencies"] == dependencies() and selection["cells"] == 8
            and selection["family_delta"] == .05
            and selection["tiers"] == {"D":.005,"R":.001,"P":.005,"H":.005},
            "Unqualified design or changed selection")
    maps = parameters()
    trials = {k:qualification(study["panels"],k,learned_both(maps,k)) for k in TRIALS}
    require(trials == study["candidates"] and selection["design"] == select(trials),
            "Invalid model selection")
    return selection


if __name__ == "__main__":
    compare()
