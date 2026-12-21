"""Score-free generation of locked text-only dilution and eligible OCR projections."""
from __future__ import annotations

from collections import Counter,defaultdict
from pathlib import Path
from dataclasses import asdict, replace

from psx25.base import signed
from psx3.render import literal,support
from psx3.seal import inputs,manifest
from psx3.stage import path,plan_path,verify
from psx3.transport import checked_bytes,unpack
from psxv2.native import TASK,POLICY
from psxv2.screen import norm,shingles
from psxv4.spacing import read_spaced
from .base import OUT,PRIVATE,code_hash,put,read,require,rows,save_rows,sha,sha_path,verify_base

STRESS = "stress_manifest.jsonl.gz"
RETRY = "ocr_manifest.jsonl.gz"
LONG = PRIVATE/"stress_inputs.jsonl.gz"
OCR = PRIVATE/"ocr_inputs.jsonl.gz"


def census(panel):
    seal = signed(manifest(panel,"json"))
    require(sha_path(manifest(panel))==seal["sha256"] and sha_path(inputs(panel))==seal["sha256_inputs"]
            and verify(panel)==seal["stage"],"Changed native assets")
    return list(rows(manifest(panel)))


def recover():
    new, audit = [],[]
    for panel in ("P","FP"):
        gold = {r["id"]:r for r in census(panel)
                if r["input_errors"].get("native")=="empty_scan"}
        if not gold:
            continue
        with path(panel,"native").open("rb") as stream:
            for unit in rows(path(panel,"jsonl.gz")):
                for obj in unit["members"]:
                    key = obj["gold"]["id"]
                    if key not in gold:
                        continue
                    g = gold.pop(key)
                    raw = checked_bytes(stream,obj["raw"])
                    require(sha(raw)==g["native_sha256"],"Changed native PDF")
                    before,after,events = read_spaced(raw)
                    require(before.original==after.original==sha(raw)
                            and set(before.failures)=={"empty_scan"} and before.text in obj["views"],
                            "Archived OCR input not reproducible")
                    valid = not after.failures
                    if valid:
                        after = replace(after,task=TASK,policy_hash=POLICY)
                        after.validate()
                        require(all(not a.reversible for a in after.atoms if a.native["type"]=="pdf_ocr"),
                                "Unexpected OCR editability")
                    errors = ",".join(sorted(set(after.failures)))
                    new.append({"id":key,"doc":asdict(after) if valid else None,"error":errors})
                    audit.append({"id":key,"unit":g["unit"],"panel":panel,
                                  "before":list(before.failures),"after":list(after.failures),
                                  "file":sha(raw),"body":after.digest if valid else None,
                                  "events":events,"support":support(after,g["layer"],None)
                                  if valid and panel=="P" else []})
                    if len(new)%20==0:
                        print("Replayed eligible OCR fixtures",len(new),flush=True)
        require(not gold,"Missing OCR input")
    return save_rows(OCR,new),save_rows(OUT/RETRY,audit)


def component_labels(data):
    parent = {r["unit"]:r["unit"] for r in data}
    first = {}
    def root(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    def attach(identifier, unit):
        a,b = root(unit),root(first.setdefault(identifier,unit))
        parent[max(a,b)] = min(a,b)
    for r in data:
        u = r["unit"]
        for component in r["linked"]:
            attach(("c",component),u)
        for value in r["texts"].values():
            for gram in shingles(norm(value),"eight"):
                attach(("8",gram),u)
    return {u:root(u) for u in parent}


def stress():
    labels = census("R")
    by_unit = defaultdict(dict)
    size = Counter(x["cluster"] for x in labels)
    for item in labels:
        by_unit[item["unit"]][item["y"]]=item
    docs = {r["id"]:unpack(r["docs"]["intact"]) for r in rows(inputs("R"))}
    hosts = {r["unit"]:r["host"]["text"] for r in rows(plan_path("R")) if r["unit"] in by_unit}
    target = sorted((u for u in by_unit if 1 in by_unit[u] and by_unit[u][1]["words"]<=32),
                    key=lambda u:sha("v4/stress/pair/"+u))[:320]
    pool = sorted((u for u,b in by_unit.items() if 1 not in b and size[b[0]["cluster"]]==1
                   and len(hosts[u].split())>=150),key=lambda u:sha("v4/stress/background/"+u))
    require(len(target)==320 and len(pool)>=6*len(target) and not set(pool)&set(target),
            "Insufficient unique benign contexts")
    data = []
    for j,unit in enumerate(target):
        donors = pool[6*j:6*j+6]
        for y,item in sorted(by_unit[unit].items()):
            body = docs[item["id"]].text
            require(sha(body)==item["consumer"]["intact"],"Changed central reading")
            text, intervals = {},{}
            (left,right), = item["support"]["intact"]
            for name,radius in (("medium",1),("long",3)):
                before = "\n\n".join(hosts[k] for k in donors[3-radius:3])+"\n\n"
                after = "\n\n"+"\n\n".join(hosts[k] for k in donors[3:3+radius])
                text[name]=before+body+after
                lo,hi = len(before)+left,len(before)+right
                require(text[name][lo:hi]==body[left:right],"Moved insertion")
                intervals[name]=[[lo,hi]]
            data.append({"id":item["id"],"unit":unit,"y":y,"donors":donors,"texts":text,
                         "support":intervals,"central":sha(body),"source":item["source"],
                         "linked":[item["cluster"],*(by_unit[k][0]["cluster"] for k in donors)]})
    clusters = component_labels(data)
    projected, metadata = [],[]
    for d in data:
        unit = d["unit"]
        text = d.pop("texts")
        projected.append({"id":d["id"],"docs":{k:asdict(literal("R",s,identity=d["id"]))
                                                for k,s in text.items()},"errors":{}})
        metadata.append({**d,"cluster":clusters[unit],"consumer":{k:sha(s) for k,s in text.items()},
                         "words":{k:len(s.split()) for k,s in text.items()}})
    return save_rows(LONG,projected),save_rows(OUT/STRESS,metadata)


def run():
    state = verify_base()
    print("Preparing paired contexts",flush=True)
    long,labels = stress()
    retry,audit = recover()
    result = {"frozen":state,"code":code_hash(("projections.py","base.py")),
              "stress":long,"stress_manifest":labels,"retry":retry,"retry_manifest":audit,
              "protocol":sha_path(Path(__file__).with_name("PROTOCOL.md"))}
    print("Input projections",put("projections.json",result),flush=True)


if __name__=="__main__":
    run()
