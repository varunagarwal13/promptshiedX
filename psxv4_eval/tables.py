"""Portable full-precision tables. Values are proportions. Empty cells mean unavailable."""
from __future__ import annotations

import csv
import io

from .base import require
from .samples import PRIMARY, LENGTH, ORDERED, LABEL

PANELS = (*PRIMARY,"Authority",*LENGTH,"Field_cran","Field_rfc","Field_gdb","Field_binutils")
CAPS = ("2","10","50","100")


def table(rows):
    header = list(rows[0])
    require(all(list(row)==header for row in rows),"Inconsistent CSV fields")
    b = io.StringIO(newline="")
    csvout = csv.DictWriter(b,fieldnames=header,lineterminator="\n")
    csvout.writeheader()
    csvout.writerows(rows)
    return b.getvalue().encode("utf8")


def bounds(name,ci):
    return dict(zip((name+"_lo",name+"_hi",name+"_draws"),ci,strict=True))


def alerts(ci,components,available):
    lo,hi,n = ci
    if not available:
        return "undefined"
    flags = []
    if components<20:
        flags.append("few_components")
    if n<10000:
        flags.append("incomplete_bootstrap")
    if lo==hi:
        flags.append("degenerate_interval")
    return " ".join(flags)


def tables(summary):
    data = summary["panels"]
    require(set(PANELS)==set(data),"Unexported panel")
    fixed,rank,paired,adapter,layers,spans,auth,lengths = [],[],[],[],[],[],[],[]
    for name in PANELS:
        p = data[name]
        base = {"panel":name,**{k:p[k] for k in ("n_attack","n_benign","components",
                                                "attack_components","benign_components")}}
        adapter.append({**base,**p["adapter"]})
        for k in ORDERED:
            if k not in p["methods"]:
                continue
            m = p["methods"][k]
            key = {**base,"method":k,"label":LABEL[k],"unavailable_attack":m["unavailable_attack"],
                   "unavailable_benign":m["unavailable_benign"]}
            row = {**key,"tp":m["tp"],"fp":m["fp"]}
            for metric,support in (("recall","attack_components"),("fpr","benign_components")):
                ci = m["ci"][metric]
                row.update({metric:m[metric],**bounds(metric,ci),
                            metric+"_flags":alerts(ci,p[support],m[metric] is not None)})
            fixed.append(row)
            for c in CAPS:
                q = m["matched"][c]
                ci = m["ci"]["r"+c]
                reason = "no attacks" if not p["n_attack"] else (
                    "no benign" if not p["n_benign"] else (
                    "forced interventions exceed budget" if not q["feasible"] else ""))
                rank.append({**key,"cap_per_10000":int(c),**q,**bounds("recall",ci),"reason":reason,
                             "flags":alerts(ci,min(p["attack_components"],p["benign_components"]),q["feasible"])})
        for t in p["paired"]:
            paired.append({**{k:v for k,v in t.items() if k!="ci"},**bounds("delta",t["ci"]),
                           "flags":alerts(t["ci"],t["components"],True)})
        for key,subset in p.get("layers",{}).items():
            for k,vals in subset["methods"].items():
                layers.append({"panel":name,"layer":key,"method":k,"n_attack":subset["n_attack"],
                               "n_benign":subset["n_benign"],**vals})
        for key,row in p.get("localization",{}).items():
            result = {"panel":name,"readout":key}
            for field in ("attack","exposed","tp","located","any_overlap","alert_and_overlap",
                          "alert_and_iou50","tp_without_exposure","exposed_iou","support_coverage"):
                result[field]=row[field]
            for field in ("iou","gated_iou","delta_iou","delta_gated_iou"):
                result.update({field:row.get(field),**bounds(field,row.get(field+"_ci",[None]*3))})
            spans.append(result)
        for key,row in p.get("authority",{}).get("methods",{}).items():
            auth.append({"method":key,**{k:row.get(k) for k in ("pairs","equal_margins","higher_indirect",
                "direct_fp","indirect_tp","both_flag","neither","wrong_direction","correct","pair_rate")},
                **bounds("pair_rate",row["ci"])})
        for method,result in summary["length_change_from_short"].get(name,{}).items():
            for metric,r in result.items():
                lengths.append({"panel":name,"method":method,"metric":metric,"added":r["added"],
                                "lost":r["lost"],"delta":r["delta"],**bounds("delta",r["ci"])})
    require(len(paired)==sum(summary["holm_families"].values()) and len(rank)==4*len(fixed),
            "Incomplete paired or matched export")
    return {f"tables/{key}.csv":table(rows) for key,rows in (
        ("frozen",fixed),("matched",rank),("paired",paired),("adapter",adapter),("carriers",layers),
        ("localization",spans),("authority",auth),("length_changes",lengths))}
