"""One pass, write-once score blocks. No label queries, policy changes or model fitting."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import islice
from time import perf_counter
import platform
import psutil
import torch

from psx25.base import signed
from psx3 import evidence
from psx3.backends import verify_models
from psx3.seal import inputs,manifest,verify_holdout
from psx3.transport import unpack
from psxv4.operating import cutoffs
from .base import (ARCHIVE,ORDER,OUT,PRIVATE,PARENT,code_hash,canonical,encode,install,
                   put,read,require,rows,save_rows,sha,sha_path,verify_base)
from .meta import Meta,hashes
from .projections import LONG,OCR,RETRY,STRESS
from .scorers import BatchDetector,explicit

STAGES = ("__init__.py","base.py","admission.py","projections.py","derived.py","meta.py",
          "download.py","scorers.py","preflight.py","score.py","PROTOCOL.md")
RECEIPTS = ("development.json","overlap.json","projections.json","derived.json",
            "preflight.json","meta.json",STRESS,RETRY)
BATCH = {"D":96,"R":48,"P":32,"H":48,"A":64,"FP":4,"FH":4,"L":8}
LOCK = OUT/"start.json"
FINISH = OUT/"closed.json"
JOURNAL = PRIVATE/"shards"
SCORES = OUT/"scores"


def check():
    state = verify_base()
    hold = verify_holdout()
    earlier = signed(PARENT/"predictions.json")
    inputs_meta = read(OUT/"development.json")
    initial = read(OUT/"overlap.json")
    extra = read(OUT/"derived.json")
    prepared = read(OUT/"projections.json")
    smoke = read(OUT/"preflight.json")
    require(inputs_meta["frozen"]==prepared["frozen"]==smoke["frozen"]==state and
            initial["dependencies"]==sha_path(OUT/"development.json")
            and inputs_meta["holdout"]==sha_path(PARENT/"holdout.json")
            and initial["holdout_rows"]==hold["rows"]==30315 and initial["added_roots"]==153
            and initial["audit"]["accepted_sha256"]==signed(PARENT/"overlap.json")["accepted_sha256"]
            and not initial["audit"]["rows_rejected"] and extra["retained_pairs"]>0
            and earlier["scores_locked"] and not earlier["tuning"] and
            smoke["matched"]==smoke["examples"] and not smoke["holdout_inference"],
            "Incomplete preflight")
    for proof in (initial["audit"],extra["audit"]):
        require(not proof["source_intersections"] and not any(proof["intersections_after_filter"].values()),
                "Nonzero retained overlap")
    for record in (prepared,inputs_meta,extra,smoke):
        require(record["code"]==code_hash(record["code"]),"Changed preflight code")
    require(all(sha_path(OUT/k)==v for k,v in extra["dependencies"].items())
            and prepared["protocol"]==code_hash(("PROTOCOL.md",))["PROTOCOL.md"]
            and prepared["stress"]["sha256"]==sha_path(LONG) and prepared["retry"]["sha256"]==sha_path(OCR)
            and prepared["stress_manifest"]["sha256"]==sha_path(OUT/STRESS)
            and prepared["retry_manifest"]["sha256"]==sha_path(OUT/RETRY),"Unbound projections")
    meta = read(OUT/"meta.json")["checkpoint"]
    require(all(meta[k]==v for k,v in hashes().items()),"Meta classifier drift")
    verify_models()
    expected = {p:signed(manifest(p,"json"))["count"] for p in ORDER[:-1]}
    expected["L"] = extra["retained_pairs"]*2
    return {"inputs":state,"scoring_code":code_hash(STAGES),"counts":expected,"batches":BATCH,
            "receipts":{k:sha_path(OUT/k) for k in RECEIPTS},"archive":sha_path(PARENT/"predictions.json"),
            "torch":str(torch.__version__),"python":platform.python_version(),"gpu":torch.cuda.get_device_name(),
            "policies":{k:{a:q.hex() for a,q in data.items()} for k,data in cutoffs().items()},
            "one_shot":True,"fit":False,"llm":False}


def feed(p):
    if p=="L":
        declined = read(OUT/"derived.json")["rejected"]
        keep = {r["id"] for r in rows(OUT/STRESS) if "L-"+r["unit"] not in declined}
        for obj in rows(LONG):
            if obj["id"] in keep:
                yield obj,None
        return
    for obj,prev in zip(rows(inputs(p)),rows(PARENT/"predictions"/(p+".jsonl.gz")),strict=True):
        require(set(obj)=={"id","docs","errors"} and obj["id"]==prev["id"],"Input mismatch")
        yield obj,prev


def batch_results(p,block,engine,meta,retries):
    out,queue,origins,std,addresses = [],[],[],[],[]
    for obj,old in block:
        key = obj["id"]
        views = {}
        entry = {"id":key,"views":views}
        out.append(entry)
        names = ("medium","long") if p=="L" else ("intact","split") if p=="R" else ("native",)
        if old:
            primary = "plain" if "plain" in obj["docs"] else names[0]
            standard = unpack(obj["docs"][primary])
            require(standard.digest==old["standard_digest"],"Changed external text")
            addresses.append(entry)
            std.append(standard)
        for name in names:
            retry = retries.get(key)
            previous = old["views"][name] if old else None
            if retry:
                require(name=="native" and obj["errors"][name]=="empty_scan","Unexpected retry")
                data,problem = retry["doc"],retry["error"]
                previous=None
            else:
                data,problem = obj["docs"][name],obj["errors"].get(name)
            if data is None:
                require(problem,"Unexplained missing document")
                views[name]={"failure":problem,"digest":None}
                continue
            doc = unpack(data)
            if p=="A":
                entry["authorization"] = explicit(doc,key)
            if p=="L":
                addresses.append(views.setdefault(name,{}))
                std.append(doc)
            slot = views.setdefault(name,{})
            queue.append((doc,previous,p in {"R","P","H","L"}))
            origins.append(slot)
    for slot,result in zip(origins,engine.score(queue),strict=True):
        slot.update(result)
    for addr,doc,z in zip(addresses,std,meta.score(std),strict=True):
        addr["external"]={**z,"body":doc.digest}
    if p=="L":
        for addr,z in zip(addresses,engine.piguard(std),strict=True):
            addr["external"]["piguard"]=z
    return out


def ac():
    b=psutil.sensors_battery()
    return None if not b else [bool(b.power_plugged),float(b.percent)]


def run(start):
    require(not FINISH.exists(),"Scoring already completed. Use the derived replay only.")
    plan = check()
    if start:
        require(not LOCK.exists() and not JOURNAL.exists(),"Scoring was already initialized")
        put(LOCK.name,plan)
    require(LOCK.is_file() and plan==read(LOCK),"New or changed scoring lock")
    # No previous outcome ledger is consumed until the complete scoring contract is locked.
    proof = evidence.check()
    require(proof["frozen"]==ARCHIVE and proof["rows"]==30315 and proof["ledger"]==plan["archive"],
            "Archived journal mismatch")
    put("archive.json",proof)
    engine = BatchDetector()
    meta = Meta()
    require(meta.proof==read(OUT/"meta.json")["checkpoint"],"Unpinned Meta parameters")
    retries={v["id"]:v for v in rows(OCR)}
    chain = sha_path(LOCK)
    journal,finished = [],{}
    print("Locked and verified. Starting sealed offline blocks.",chain,ac(),flush=True)
    for p in ORDER:
        count = plan["counts"][p]
        total = (count+BATCH[p]-1)//BATCH[p]
        stream = iter(feed(p))
        paths = []
        begin = perf_counter()
        for j in range(total):
            batch = list(islice(stream,BATCH[p]))
            require(len(batch)==min(BATCH[p],count-j*BATCH[p]),"Wrong batch size")
            key = f"{p}-{j:05d}"
            tag = {"shard":key,"count":len(batch),"previous":chain,
                   "id_sha256":sha(canonical([r["id"] for r,_ in batch]))}
            shard = JOURNAL/(key+".jsonl.gz")
            seal = JOURNAL/(key+".json")
            marker = JOURNAL/(key+".begin")
            if seal.exists():
                record = read(seal)
                require(record["tag"]==tag and marker.read_bytes()==encode(tag)
                        and sha_path(shard)==record["sha256"],"Stale or mismatched shard")
            else:
                require(not marker.exists() and not shard.exists(),"In-flight "+key+" needs review")
                marker.parent.mkdir(exist_ok=True,parents=True)
                with marker.open("xb") as f:
                    f.write(encode(tag))
                when=perf_counter()
                results = batch_results(p,batch,engine,meta,retries)
                require([r["id"] for r in results]==[r["id"] for r,_ in batch],"Outcome misalignment")
                stats=save_rows(shard,results)
                record = {**stats,"tag":tag,"seconds":perf_counter()-when,"power":ac(),
                          "peak_reserved_mib":torch.cuda.max_memory_reserved()/2**20,
                          "peak_allocated_mib":torch.cuda.max_memory_allocated()/2**20}
                install(seal,encode(record))
            chain = sha_path(seal)
            journal.append(record)
            paths.append(shard)
            if j%16==0 or j+1==total:
                print("Sealed",p,j+1,"/",total,round(perf_counter()-begin,1),"s",
                      record["peak_reserved_mib"],"MiB",record["power"],flush=True)
        require(next(stream,None) is None,"Unconsumed sample")
        stats = save_rows(SCORES/(p+".jsonl.gz"),(v for path in paths for v in rows(path)))
        require(stats["count"]==count,"Wrong panel size")
        finished[p]=stats
    require(check()==plan,"Changed dependencies during scoring")
    log = save_rows(OUT/"journal.jsonl.gz",journal)
    result = {"archive":sha_path(OUT/"archive.json"),"lock":sha_path(LOCK),"end":chain,"panels":finished,
              "journal":log,"scored_once":True,"retuned":False,"post_freeze_llm":False}
    print("Complete",put(FINISH.name,result),flush=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("stage",choices=("begin","resume","check"))
    args=cli.parse_args()
    if args.stage=="check":
        print(sha(canonical(check())))
    else:
        run(args.stage=="begin")
