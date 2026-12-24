"""Align signed controls, route-specific decisions and linked panels from sealed records."""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np

from psx3 import panels as prior
from psx3.metrics import Scores
from .base import MODE, NORM, OUT, read, require, rows
from .ledger import OCR, SCORES, stress_rows

PRIMARY = prior.MAIN
LENGTH = ("StressShort","StressMedium","StressLong")
ORDERED = ("v4","norm","fused","first","local","boundary","parser512","parsermax",
           "reader512","readermax","piguard","meta512","meta_max")
LABEL = {"v4":"v4","norm":"Norm-only","fused":"v3-Fused","first":"PA first","local":"PA local",
         "boundary":"PA joint","parser512":"PA native 512","parsermax":"PA native max",
         "reader512":"PA retry 512","readermax":"PA retry max","piguard":"PIGuard",
         "meta512":"PG2 first","meta_max":"PG2 max"}
POLICY = {"v4":MODE,"norm":NORM,"fused":"v3_fused","first":"protectai_first512",
          "reader512":"protectai_first512","parser512":"protectai_first512",
          **{k:"protectai_local_max" for k in ("local","boundary","readermax","parsermax")}}


def decisions(values,key,groups,policy):
    risks = np.array([float.fromhex(v) if v is not None else math.nan for v in values])
    limits = [float.fromhex(policy[POLICY[key]][g]) if key in POLICY else 0. for g in groups]
    return Scores(risks,(risks>limits)|~np.isfinite(risks))


@dataclass
class Study:
    name: str
    gold: list
    current: list
    old: list
    supports: list
    old_supports: list
    scores: dict
    components: np.ndarray
    auth: list | None = None

    @property
    def y(self):
        return np.array([bool(g["y"]) for g in self.gold])

    def subset(self,name,idx,components=None):
        def take(items):
            return [items[i] for i in idx]
        return Study(name,take(self.gold),take(self.current),take(self.old),take(self.supports),
                     take(self.old_supports),{k:v.take(idx) for k,v in self.scores.items()},
                     self.components[idx] if components is None else components)


def standard(name,policy,retries):
    old = prior.load(name)
    parts = ("FP","FH") if name=="Field" else (prior.ORIGIN[name],)
    data = [r for p in parts for r in rows(SCORES/(p+".jsonl.gz"))]
    require([r["id"] for r in data]==[g["id"] for g in old.gold],"Bad archive alignment")
    current = [r["views"][k] for r,k in zip(data,old.views,strict=True)]
    old_supports = [g["support"].get(k,[]) for g,k in zip(old.gold,old.views,strict=True)]
    supports = [retries[g["id"]]["support"] if g["id"] in retries else s
                for g,s in zip(old.gold,old_supports,strict=True)]
    values = {k:[r.get(k) for r in current] for k in ("v4","norm")}
    for k in ("meta512","meta_max"):
        values[k]=[r["external"][k] for r in data]
    if name.startswith(("PDF","HTML","Field")):
        for i,k in enumerate(("reader512","readermax"),1):
            values[k]=[v["primary_features"][i] if "failure" not in v else None for v in current]
    scores = {k:decisions(v,k,old.groups,policy) for k,v in values.items()}
    for k in ("fused","piguard",*prior.controls(name)):
        scores[k]=old.score(k)
        if k in POLICY:
            expected = decisions([x.hex() for x in scores[k].risk],k,old.groups,policy)
            require(np.array_equal(expected.alert,scores[k].alert),"Control tier drift")
    for k in ("first","local","fused"):
        require(k in scores,"Missing control")
    c = np.array([g["panel"]+"/"+g["cluster"] if name=="Field" else g["cluster"] for g in old.gold])
    auth = [r["authorization"] for r in data] if name=="Authority" else None
    return Study(name,old.gold,current,old.refs,supports,old_supports,scores,c,auth)


def stress(intact,policy):
    gold = stress_rows()
    linkage = np.array([g["cluster"] for g in gold])
    lookup = {g["id"]:i for i,g in enumerate(intact.gold)}
    idx = np.array([lookup[g["id"]] for g in gold])
    short = intact.subset(LENGTH[0],idx,linkage)
    records = list(rows(SCORES/"L.jsonl.gz"))
    members = {}
    donors = set()
    for g,s,e in zip(gold,short.gold,records,strict=True):
        require(g["id"]==e["id"]==s["id"] and g["unit"]==s["unit"] and g["y"]==s["y"]
                and g["central"]==s["consumer"]["intact"] and g["linked"][0]==s["cluster"]
                and (not g["y"] or s["words"]<=32),"Changed short subset")
        u = g["unit"]
        if u not in members:
            require(len(set(g["donors"]))==6 and not donors.intersection(g["donors"]),"Donor reused")
            donors.update(g["donors"])
            members[u]={}
        members[u][g["y"]]=g
    require(len(members)*2==len(gold) and not donors.intersection(members)
            and all(set(t)=={0,1} and t[0]["cluster"]==t[1]["cluster"]
                    and t[0]["donors"]==t[1]["donors"] for t in members.values()),"Incomplete stress pair")
    yield short
    for name,layout in zip(LENGTH[1:],("medium","long"),strict=True):
        v = [r["views"][layout] for r in records]
        values = {k:[r[k] for r in v] for k in ("v4","norm")}
        values["fused"]=[r["archive_on_reader"] for r in v]
        for i,k in enumerate(("first","local"),1):
            values[k]=[r["primary_features"][i] for r in v]
        for k in ("piguard","meta512","meta_max"):
            values[k]=[r["external"][k] for r in v]
        scores = {k:decisions(x,k,["R"]*len(v),policy) for k,x in values.items()}
        require(set(scores)==set(short.scores),"Incomplete stress controls")
        refs = [{"top":{"intervals":r["top"]}} for r in v]
        supports = [g["support"][layout] for g in gold]
        yield Study(name,gold,v,refs,supports,supports,scores,linkage)


def studies():
    plan = read(OUT/"start.json")
    policy = plan["policies"]
    retries = {r["id"]:r for r in rows(OCR)}
    for name in (*PRIMARY,"Authority"):
        data = standard(name,policy,retries)
        yield data
        if name=="Intact":
            yield from stress(data,policy)
        if name=="Field":
            for source in sorted({g["source"] for g in data.gold}):
                idx = np.array([i for i,g in enumerate(data.gold) if g["source"]==source])
                yield data.subset("Field_"+source,idx)
