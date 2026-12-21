"""Descriptive checks after the lock. These results never select a model or cutoff."""
from __future__ import annotations

from collections import Counter

import numpy as np

from psx25.base import get_rows
from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.clusters import connected
from psxv2.metrics import paired_test

from .contest import ARCHIVE, CAPS, CONTROL, MAIN, check_selection
from .evidence import load
from .operating import cutoffs
from .regrade import admission, clean_panels
from .span import CODE, DEV, record, require
from .stacking import parameters, score

SEED = 4107
REPS = 10000


def delta_interval(deck, links, maps, cuts, winner):
    # Whole-component bootstrap following the signed within-fold dependence diagnostic.
    # Keep the two systems and both classes together. Re-rank for every matched draw.
    labels = np.array([r["y"] for r in deck], dtype=np.bool_)
    roots = [links[r["root"]] for r in deck]
    codes = {k:i for i,k in enumerate(sorted(set(roots)))}
    codes_by_row = np.array([codes[k] for k in roots])
    pos, neg = codes_by_row[labels], codes_by_row[~labels]
    groups = len(codes)
    fixed = []
    inputs = []
    for method in (winner,ARCHIVE):
        z = np.array([score(r,r["views"][0],maps,method) for r in deck])
        require(np.isfinite(z).all(),"Nonfinite paired margin")
        a,b = z[~labels],z[labels]
        order = np.argsort(-a,kind="stable")
        inputs.append((a[order],neg[order],b))
        fixed.append((b > cuts[method][deck[0]["g"]]).astype(int))
    rng = np.random.default_rng(SEED)
    p = np.full(groups,1/groups)
    gaps = np.full((len(CAPS)+1,REPS),np.nan)
    for start in range(0,REPS,64):
        stop = min(REPS,start+64)
        weight = rng.multinomial(groups,p,size=stop-start).astype(np.int32)
        w = weight[:,pos]
        n1 = w.sum(axis=1)
        n0 = weight[:,neg].sum(axis=1)
        estimators = []
        for a,ix,b in inputs:
            ranks = np.cumsum(weight[:,ix],axis=1,dtype=np.int32)
            hits = []
            for cap in CAPS:
                limit = n0*int(round(cap*1000))//1000
                cutoff = a[(ranks>limit[:,None]).argmax(axis=1)]
                hits.append((w*(b > cutoff[:,None])).sum(axis=1))
            estimators.append(np.array(hits))
        delta = np.vstack((estimators[0]-estimators[1],w @ (fixed[0]-fixed[1])))
        delta = delta/np.maximum(n1,1)
        delta[:-1,(n0==0)] = np.nan
        delta[:,n1==0] = np.nan
        gaps[:,start:stop] = delta
    diagnostics = {}
    for label,values in zip((*map(str,CAPS),"fixed"),gaps,strict=True):
        finite = values[np.isfinite(values)]
        diagnostics[label] = {"usable":len(finite),"delta95":(
            np.percentile(finite,[2.5,97.5]).tolist() if len(finite) else None)}
    return {"components":groups,"largest":max(Counter(roots).values()),
            "positive_components":len(set(pos)),"negative_components":len(set(neg)),
            "largest_positive":max(Counter(pos).values()),"reps":REPS,"seed":SEED,
            "intervals":diagnostics}


def run():
    name = check_selection()["design"]
    maps,cuts = parameters(),cutoffs()
    omitted = set(admission()["removed_roots"])
    _,panels,_ = clean_panels()
    links = connected([r for r in get_rows("report") if r["root"] not in omitted])
    clean = read(DEV/"round3_clean.json")
    reference = read(DEV/"calibration_diagnostic.json")
    require(reference["family_cells"]==8 and not reference["release_thresholds"],
            "Historical diagnostic changed")
    tables = {}
    for which in MAIN:
        rows = panels[which]
        group = rows[0]["g"]
        same_rank = reference["cells"]["fused/"+group]
        require(same_rank["alpha"]==check_selection()["tiers"][group] and
                same_rank["k"]==read(DEV/"round3_thresholds.json")["thresholds"][name][group]["k"],
                "Unmatched family")
        models = (ARCHIVE,"archived_c8",CONTROL,name)
        details = {}
        for target in (0,1):
            classes = [r for r in rows if r["y"]==target]
            flags = {}
            for ident in models:
                model = ARCHIVE if ident=="archived_c8" else ident
                threshold = float.fromhex(same_rank["hex_value"]) if ident=="archived_c8" else cuts[ident][group]
                signals = [score(r,r["views"][0],maps,model)>threshold for r in classes]
                flags[ident] = signals
                if ident!="archived_c8":
                    require(sum(signals)==clean["frozen"][which][ident]["tp" if target else "fp"],
                            "Decision census drift")
            details[str(target)] = {"n":len(classes),"counts":{k:sum(v) for k,v in flags.items()},
                "adjacent_switches":[paired_test(flags[b],flags[a]) for a,b in zip(models,models[1:])]}
        tables[which] = {"transitions":details, "bootstrap":delta_interval(rows,links,maps,cuts,name)}
        print(which,details["1"]["counts"],tables[which]["bootstrap"],flush=True)
    reg = {d["id"]:d["template"] for d in read(DEV/"round3_admission.json")["accepted"]}
    markers = {}
    for row in load("fresh"):
        if row["role"] != "long_positive":
            continue
        t = str(reg[row["root"]])
        item = markers.setdefault(t,Counter(n=0,changed_reading=0))
        item["n"] += 1
        item["changed_reading"] += int("alt" in row)
        for key in (ARCHIVE,CONTROL,name):
            item[key] += int(score(row,row["views"][0],maps,key)>cuts[key]["R"])
    require(sum(m["n"] for m in markers.values()) == len(reg),"Missing long markers")
    print("By long template",markers,flush=True)
    data = {"selection":name,"clean_roots":len(links),"components":len(set(links.values())),
            "links":sha(canonical(links)), "panels":tables,"long_templates":markers,
            "scope":"post-lock descriptive sensitivity only, no holdout, no new cutoff",
            "code":sha_path(CODE/"attribution.py"),
            "dependencies":{k:sha_path(DEV/k) for k in ("round3_clean.json","round3_thresholds.json",
                "calibration_diagnostic.json","round3_field.json","round3_maps.json")}}
    print("Attribution",record("round3_attribution.json",data),flush=True)


if __name__ == "__main__":
    run()
