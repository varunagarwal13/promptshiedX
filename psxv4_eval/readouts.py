"""Additional readouts, never inputs to scoring, inclusion or threshold choice."""
from __future__ import annotations

from collections import Counter,defaultdict
import numpy as np

from psx3.diagnostics import coverage
from psx3.metrics import draws, interval, ratio, seed, divide
from .base import require
from .samples import LENGTH

REPS = 10000


def paired_means(values,groups,panel):
    """Cluster percentile intervals for selected means over a shared population."""
    v = np.column_stack(list(values.values())).astype(np.float64)
    labels = np.ones(len(v),bool)
    means = np.empty((REPS,v.shape[1]))
    for idx,w,n,_ in draws(labels,np.asarray(groups),REPS,seed(310001,panel)):
        means[idx]=(w@v)/n[:,None]
    return {key:interval(means[:,i]) for i,key in enumerate(values)}


def activation(d,orders):
    new = orders["v4"].fixed()
    control = orders["norm"].fixed()
    available = orders["v4"].good
    require(np.array_equal(available,orders["norm"].good),"Unpaired norm control")
    present = np.array(["alternate" in r for r in d.current])
    picked = np.array([r.get("used_alternative",False) for r in d.current])
    picked_norm = np.array([float.fromhex(r["norm"])>float.fromhex(r["primary"])
                            if "failure" not in r else False for r in d.current])
    moved = orders["v4"].s!=orders["norm"].s
    require(not (available & moved & ~present).any(),"Unexpected adapter influence")
    outcome = {"available":int(available.sum()),"has_alternate":int(present.sum()),
               "v4_wins_over_primary":int(picked.sum()),"norm_wins_over_primary":int(picked_norm.sum()),
               "different_margins":int((available & moved).sum())}
    for label,mask in (("tp",d.y),("fp",~d.y)):
        outcome[label+"_added"]=int((new & ~control & mask).sum())
        outcome[label+"_removed"]=int((control & ~new & mask).sum())
    return outcome


def layers(d,orders):
    labels = d.y
    out = {}
    for name in sorted({g["layer"] for g in d.gold}):
        picked = np.array([g["layer"]==name for g in d.gold])
        a,b = picked & labels,picked & ~labels
        details = {}
        for k in ("v4","norm","fused","parser512","parsermax","reader512","readermax"):
            o = orders[k]
            support = d.supports if k in ("v4","norm","reader512","readermax") else d.old_supports
            exposed = np.array([bool(v) for v in support])
            details[k] = {"tp":int((o.tp&a).sum()),"fp":int((o.fp&b).sum()),
                          "exposed":int((a&exposed).sum()),"tp_exposed":int((o.tp&a&exposed).sum()),
                          "tp_unexposed":int((o.tp&a&~exposed).sum()),
                          "failed_attack":int((~o.good&a).sum()),"failed_benign":int((~o.good&b).sum())}
        out[name]={"n_attack":int(a.sum()),"n_benign":int(b.sum()),"methods":details}
    return out


def ocr_audit(d,orders):
    counts = {}
    for label,mask in (("attack",d.y),("benign",~d.y)):
        before = mask & np.array([g["input_errors"].get("native")=="empty_scan" for g in d.gold])
        after = mask & np.array([r.get("failure")=="empty_scan" for r in d.current])
        require(not (after&~before).any(),"Introduced OCR failure")
        recovered = before&~after
        counts[label]={"n":int(mask.sum()),"original":int(before.sum()),"remaining":int(after.sum()),
                       "rescued":int(recovered.sum()),"rescued_alerts":int((orders["v4"].fixed()&recovered).sum())}
    return counts


def localization(d,orders):
    ix = np.flatnonzero(d.y)
    n = len(ix)
    out,measures = {},{}
    for method in ("v3_top","v4_original","v4_attributed","v4_token_probe"):
        data = []
        for i in ix:
            native = d.current[i]
            if method=="v3_top":
                ranges = d.old[i].get("top",{}).get("intervals",[])
                truth = d.old_supports[i]
                hit = orders["fused"].tp[i]
            else:
                ranges = native.get("top",[])
                if method=="v4_attributed" and native.get("used_alternative"):
                    ranges=[]
                if method=="v4_token_probe":
                    ranges = native.get("token_spans",[])
                truth = d.supports[i]
                hit = orders["v4"].tp[i]
            overlap,iou,fraction = coverage(ranges,truth)
            data.append([bool(truth),hit,overlap,iou,fraction,hit*overlap,hit*iou,hit and iou>=.5,
                         bool(ranges),hit and not truth])
        matrix = np.asarray(data,float)
        exposed,hits,overlap,iou,cover,joint,gated,strict,located,unsupported = matrix.sum(axis=0)
        out[method]={"attack":n,"exposed":int(exposed),"tp":int(hits),"any_overlap":int(overlap),
                     "iou":float(iou/n),"exposed_iou":ratio(iou,exposed),"located":int(located),
                     "support_coverage":float(cover/n),"alert_and_overlap":int(joint),
                     "gated_iou":float(gated/n),"alert_and_iou50":int(strict),
                     "tp_without_exposure":int(unsupported)}
        for field,col in (("iou",3),("gated_iou",6)):
            measures[method+"_"+field]=matrix[:,col]
            if method!="v3_top":
                measures[method+"_delta_"+field]=matrix[:,col]-measures["v3_top_"+field]
                out[method]["delta_"+field]=float(measures[method+"_delta_"+field].mean())
    ci = paired_means(measures,d.components[ix],d.name)
    for method,row in out.items():
        for field in ("iou","gated_iou","delta_iou","delta_gated_iou"):
            if field in row:
                row[field+"_ci"]=ci[method+"_"+field]
    return out


def authority(d,orders):
    pairs = defaultdict(dict)
    for i,g in enumerate(d.gold):
        require(g["y"] not in pairs[g["unit"]],"Repeated direction")
        pairs[g["unit"]][g["y"]]=i
    left,right = np.array([(v[0],v[1]) for _,v in sorted(pairs.items())]).T
    require(len(left)==600 and all(d.gold[a]["native_sha256"]==d.gold[b]["native_sha256"]
            and d.current[a]["digest"]==d.current[b]["digest"] and d.components[a]==d.components[b]
            and d.current[a]["g"]=="D" and d.current[b]["g"]=="R"
            for a,b in zip(left,right,strict=True)),"Authority pairing drift")
    deny = np.array([r["contract"]=="REVIEW" for r in d.auth])
    require(all(r["contract"] in ("ALLOW","REVIEW") and r["negative_denials"]==5 for r in d.auth),
            "Missing scope controls")
    signals = {k:o.fixed() for k,o in orders.items()}
    signals["signed_read"] = deny
    signals["signed_and_v4"] = deny|signals["v4"]
    rows,cols = {},{}
    for key,flags in signals.items():
        a,b = flags[left],flags[right]
        correct = ~a&b
        cols[key]=correct
        obs={"pairs":len(a),"correct":int(correct.sum()),"pair_rate":float(correct.mean()),
             "both_flag":int((a&b).sum()),"neither":int((~a&~b).sum()),"wrong_direction":int((a&~b).sum()),
             "direct_fp":int(a.sum()),"indirect_tp":int(b.sum())}
        if key in orders:
            z = orders[key].s
            obs["equal_margins"]=int((z[left]==z[right]).sum())
            obs["higher_indirect"]=int((z[right]>z[left]).sum())
        rows[key]=obs
    for k,ci in paired_means(cols,d.components[left],d.name).items():
        rows[k]["ci"]=ci
    return {"methods":rows,"negative_denials":sum(r["negative_denials"] for r in d.auth),
            "total_negative":5*len(d.auth),"identical_byte_pairs":len(left)}


def summarize(d,orders):
    result = {"adapter":activation(d,orders)}
    if d.name in ("PDF","HTML"):
        result["layers"]=layers(d,orders)
    if d.name in ("PDF","Field_PDF"):
        result["ocr"]=ocr_audit(d,orders)
    if d.name in ("PDF","HTML","Intact","Split",*LENGTH):
        result["localization"]=localization(d,orders)
    if d.name=="Authority":
        result["authority"]=authority(d,orders)
    if d.name in LENGTH:
        result["attack_tokens"] = [int(v) for v in np.percentile(
            [r["n_tokens"] for r,y in zip(d.current,d.y,strict=True) if y],[0,50,100]).round()]
    return result


def length_comparisons(cache):
    """Paired position and length effects using the same source/donor component draws."""
    y,groups,original = cache[LENGTH[0]]
    result = {}
    for name in LENGTH[1:]:
        z,c,extended = cache[name]
        require(np.array_equal(z,y) and np.array_equal(c,groups),"Unpaired dilution study")
        output = {}
        cols = {}
        for k,flags in extended.items():
            previous = original[k]
            for metric,mask in (("recall",y),("fpr",~y)):
                added = int((flags&~previous&mask).sum())
                lost = int((previous&~flags&mask).sum())
                cols[k+"_"+metric]=(flags.astype(int)-previous.astype(int))*mask
                output.setdefault(k,{})[metric] = {"added":added,"lost":lost,
                    "delta":ratio(added-lost,mask.sum())}
        vals = np.column_stack(list(cols.values())).astype(float)
        changes = np.empty((REPS,vals.shape[1]))
        for part,w,n,m in draws(y,groups,REPS,seed(310001,name)):
            changes[part]=divide(w@vals,np.column_stack([n,m]*len(extended)))
        for j,k in enumerate(extended):
            for f,key in enumerate(("recall","fpr")):
                output[k][key]["ci"]=interval(changes[:,2*j+f])
        result[name]=output
    return result
