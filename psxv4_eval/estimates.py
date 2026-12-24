"""Registered CPU analysis. Never fit a cutoff from the evaluation panel."""
from __future__ import annotations

from collections import defaultdict
import argparse

import numpy as np
from psx3.metrics import (BINARY, CAPS, METRICS, RANK, Ordered, bootstrap, comparison,
                          holm, interval, seed)
from .base import OUT, PARENT, encode, install, read, require, sha
from .ledger import audit
from .readouts import REPS, length_comparisons, summarize
from .samples import PRIMARY, LENGTH, ORDERED, studies

FILE = OUT/"metrics_summary.json"
ENDPOINTS = (*BINARY,*RANK)


def value(pt,metric):
    if metric in BINARY:
        return pt[metric]
    return pt["matched"][metric[1:]]["recall"]


def ci(x,available):
    a,b,n = interval(x)
    return [a,b,n] if available else [None,None,n]


def check_point(y,o,pt,masks):
    """Independent tie scan with explicit integer budgets and unavailability charges."""
    neg = ~y
    op = masks["op"]
    require(pt["tp"]==int((op&y).sum()) and pt["fp"]==int((op&neg).sum())
            and not (op&y&~o.good).any() and not (~op&neg&~o.good).any(),"Bad failure accounting")
    for cap in CAPS:
        key = "r"+str(cap)
        q = pt["matched"][str(cap)]
        capmax = int(neg.sum())*cap//10000
        forced = int((~o.good&neg).sum())
        if not y.any() or not neg.any() or forced>capmax:
            require(not q["feasible"] and key not in masks and q["recall"] is None,
                    "Undeclared infeasibility")
            continue
        # The first prohibited benign observation excludes its complete tie group.
        benign = np.sort(o.s[neg&o.good])[::-1]
        j = capmax-forced
        accepted = o.good & (o.s>benign[j]) if j<len(benign) else o.good.copy()
        accepted |= neg&~o.good
        require(q["feasible"] and np.array_equal(masks[key],accepted)
                and int((accepted&y).sum())==q["tp"] and int((accepted&neg).sum())==q["fp"]
                and q["fp"]<=capmax==q["allowed_fp"],"Matched cap cross-check failed")


def points(d,archive):
    y = d.y
    orders = {k:Ordered(y,d.scores[k]) for k in ORDERED if k in d.scores}
    require(set(orders)==set(d.scores),"Unreported comparator")
    pts,masks = {},{}
    historical = archive.get(d.name,{}).get("methods",{})
    count = 0
    for k,o in orders.items():
        pt,m = o.point(masks=True)
        check_point(y,o,pt,m)
        if k in historical:
            require(all(pt[a]==historical[k][a] for a in ("tp","fp","recall","fpr","matched",
                "unavailable_benign","unavailable_attack")),"Archived point estimate changed "+d.name+"/"+k)
            count+=1
        pts[k]={a:b for a,b in pt.items() if a not in ("iid_upper95","auroc","auprc")}
        masks[k]=m
    return orders,pts,masks,count


def summaries(d,pts,masks,samples):
    """Common-draw differences. Tests use the fixed observed assignments as registered."""
    y = d.y
    tests = []
    for k,pt in pts.items():
        pt["ci"]={}
        for metric in ENDPOINTS:
            j = METRICS.index(metric)
            valid = value(pt,metric) is not None
            pt["ci"][metric]=ci(samples[k][:,j],valid)
            if k=="v4" or not valid or value(pts["v4"],metric) is None:
                continue
            event = "op" if metric in BINARY else metric
            mask = ~y if metric=="fpr" else y
            a,b = masks["v4"][event][mask],masks[k][event][mask]
            delta = (int(a.sum())-int(b.sum()))/len(a)
            if metric=="fpr":
                a,b = ~a,~b
            key = "/".join((d.name,k,metric))
            comp = comparison(a,b,d.components[mask],REPS,seed(310002,key))
            family = ("primary" if d.name in PRIMARY else "supplemental")+(
                        "_fixed" if metric in BINARY else "_matched")
            require(abs(value(pts["v4"],metric)-value(pt,metric)-delta)<1.e-14,"Test misaligned")
            tests.append({"family":family,"panel":d.name,"comparator":k,"metric":metric,
                          "delta":delta,"ci":interval(samples["v4"][:,j]-samples[k][:,j]),**comp})
    return tests


def compute(*,check_only=False):
    receipt = audit()
    archive = read(PARENT/"metrics_summary.json")["panels"]
    contexts,panels,families = {},{},defaultdict(list)
    matched = 0
    for d in studies():
        y = d.y
        orders,pts,masks,count = points(d,archive)
        matched+=count
        extra = summarize(d,orders)
        if d.name in LENGTH:
            contexts[d.name]=(y,d.components,{k:x["op"] for k,x in masks.items()})
        if check_only:
            print("Checked",d.name,len(y),count,flush=True)
            continue
        rng = seed(310001,d.name)
        # Share computation for controls with bit-identical margins AND decisions.
        keys = {}
        aliases = {}
        for k,o in orders.items():
            aliases[k]=keys.setdefault((o.s.tobytes(),o.fixed().tobytes()),k)
        raw = bootstrap(y,d.components,{k:orders[k] for k in keys.values()},REPS,rng)
        samples = {k:raw[j] for k,j in aliases.items()}
        tests = summaries(d,pts,masks,samples)
        for row in tests:
            families[row["family"]].append(row)
        panels[d.name]={"n_attack":int(y.sum()),"n_benign":int((~y).sum()),
            "components":len(set(d.components)),"attack_components":len(set(d.components[y])),
            "benign_components":len(set(d.components[~y])),"seed":rng,
            "methods":pts,"paired":tests,**extra}
        print("Computed",d.name,len(y),"records",len(tests),"contrasts",flush=True)
    lengths = length_comparisons(contexts)
    if check_only:
        print("Validated archived sets",matched,"and diagnostic pairs",len(lengths))
        return
    for entries in families.values():
        holm(entries,"permutation")
        holm(entries,"mcnemar")
    return {"schema":"psxv4.phase2.1","ledger":receipt,"archived_method_panels_exact":matched,
            "panels":panels,"matched_caps_per_10000":list(CAPS),"linked_bootstrap":REPS,
            "length_change_from_short":lengths,"holm_families":{k:len(v) for k,v in families.items()},
            "ci":"[lower,upper,valid_draws], paired percentile 95%, fractional units",
            "paired_delta":"v4 minus comparator, negative FPR favors v4",
            "tests":"two-sided sign flip by linked component, row McNemar descriptive",
            "reranked_bootstrap":True,"tuning":False,"live_llm":False}


def derive(replay=False):
    data = encode(compute())
    if replay:
        require(FILE.read_bytes()==data,"Summary replay mismatch")
    else:
        install(FILE,data)
    return sha(data)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("mode",choices=("check","build","replay"))
    mode = cli.parse_args().mode
    if mode=="check":
        compute(check_only=True)
    else:
        print(mode,derive(mode=="replay"))
