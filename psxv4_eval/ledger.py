"""CPU-only audit of the write-once ledger, independent of private model caches."""
from __future__ import annotations

from collections import Counter
from itertools import islice
import math

from psx3 import evidence
from psxv4.operating import cutoffs
from psxv4.stacking import parameters, margin

from .base import (ARCHIVE, CODE, DEV, MODE, NORM, ORDER, OUT, PARENT, PRIVATE,
                   canonical, code_hash, encode, git, read, require, rows, sha, sha_path, verify_base)

PREREG = "f86705cc64e8e233ce77adc26d56b378f264fe13"
SCORES = OUT/"scores"
STRESS = OUT/"stress_manifest.jsonl.gz"
OCR = OUT/"ocr_manifest.jsonl.gz"


def stress_rows():
    d = read(OUT/"derived.json")
    return [g for g in rows(STRESS) if "L-"+g["unit"] not in d["rejected"]]


def locked_sources(local=False):
    plan = read(OUT/"start.json")
    done = read(OUT/"closed.json")
    git("merge-base","--is-ancestor",PREREG,"HEAD")
    require(plan["inputs"]==verify_base() and plan["one_shot"] and not plan["fit"] and not plan["llm"]
            and done["scored_once"] and not done["retuned"] and not done["post_freeze_llm"]
            and sha_path(OUT/"start.json")==done["lock"]
            and sha_path(OUT/"archive.json")==done["archive"]
            and sha_path(PARENT/"predictions.json")==plan["archive"],"Unbound start or closing record")
    require(plan["scoring_code"]==code_hash(plan["scoring_code"]),"Scoring code changed")
    for prefix,folder,assets in (("psxv4_eval",CODE,plan["scoring_code"]),
                                  ("results/v4_holdout",OUT,plan["receipts"])):
        for file,digest in assets.items():
            require(sha_path(folder/file)==digest==sha(git("show",f"{PREREG}:{prefix}/{file}")),
                    "Changed pre-score object "+file)
    proof = read(OUT/"archive.json")
    require(proof==evidence.check() and proof["frozen"]==ARCHIVE and proof["rows"]==30315,
            "Signed archive verification failed")
    require({m:{g:v.hex() for g,v in d.items()} for m,d in cutoffs().items()}==plan["policies"],
            "Frozen cutoffs changed")
    gate = read(OUT/"overlap.json")
    other = read(OUT/"derived.json")
    require(gate["development_rows"]==84154 and gate["added_roots"]==153
            and gate["holdout_rows"]==30315 and gate["audit"]["rows_rejected"]==0
            and gate["audit"]["rows_out"]==gate["holdout_units"]
            and other["retained_pairs"]+len(other["rejected"])==320
            and plan["counts"]["L"]==2*other["retained_pairs"],"Admission mismatch")
    for obj in (gate,other):
        a = obj["audit"]
        require(not a["source_intersections"] and not any(a["intersections_after_filter"].values()),
                "Leaked accepted data")
    if local:
        from .score import check
        require(check()==plan,"Local assets changed")
        require(sha_path(PRIVATE/"extra_views.jsonl.gz")==read(OUT/"development.json")["extra_views"]["sha256"],
                "Local supplement changed")
    return plan,done


def recompute(v,maps):
    base = [float.fromhex(a) for a in v["primary_features"]]
    alternate = None
    if "alternate" in v:
        z = [float.fromhex(a) for a in v["alternate_features"]]
        alternate = {"base":z[:3],"span":z[3:]}
    for target,model,view in (("v4",MODE,alternate),("norm",NORM,alternate),("primary",MODE,None)):
        got = margin(v["g"],base,[],view,maps,model)
        require(math.isfinite(got) and got.hex()==v[target],"Unreproducible fusion")
    require(v["used_alternative"]==(float.fromhex(v["v4"])>float.fromhex(v["primary"])),
            "Wrong attribution")


def external(z,digest):
    require(z["body"]==digest and z["windows"]>0 and z["tokens"]>0
            and -math.inf<float.fromhex(z["meta512"])<=float.fromhex(z["meta_max"])<math.inf,
            "Unbound external classifier")


def validate(p,g,old,r,retries,maps,variants,stats):
    require(g["id"]==r["id"],"Changed row order")
    k = g["id"]
    names = ("medium","long") if p=="L" else ("intact","split") if p=="R" else ("native",)
    require(set(r["views"])==set(names),"Missing reading")
    if old:
        external(r["external"],old["standard_digest"])
    retry = retries.pop(k,None)
    if retry:
        require(g["input_errors"]["native"]=="empty_scan" and retry["file"]==g["native_sha256"]
                and retry["unit"]==g["unit"] and retry["panel"]==p,"Changed OCR eligibility")
    for name in names:
        v = r["views"][name]
        expected = retry["body"] if retry else g["consumer"][name]
        require(v["digest"]==expected,"Changed reader digest")
        if p=="L":
            external(v["external"],expected)
            require(math.isfinite(float.fromhex(v["external"]["piguard"])),"PIGuard unbound")
        stats["presentations"]+=1
        if "failure" in v:
            require(retry and v["failure"]==",".join(sorted(set(retry["after"])))
                    and expected is None,"Unexplained refusal")
            stats["unavailable"]+=1
            continue
        route = ("R" if g["y"] else "D") if p=="A" else "R" if p=="L" else p[-1]
        require(route==v["g"] and v["n_tokens"]>0,"Route mismatch")
        if old and not retry:
            prior = old["views"][name]
            require(prior["g"]==route and prior["tokens"]==v["n_tokens"]
                    and prior["scores"]["fused"]==v["archive_on_reader"]
                    and prior["top"]["intervals"]==v["top"]
                    and v["primary_features"][1:]==[prior["scores"][key] for key in
                        ("protectai_first512","protectai_local_max")],"Baseline drift")
        if v["reuse"]:
            require(old and not retry and v["archive_on_reader"]==v["primary_features"][0],
                    "Invalid teacher reuse")
            stats["inherited"]+=1
        recompute(v,maps)
        stats["recomputed_decision_margins"]+=1
        if "alternate" in v and name!="split":
            variants[p+"/"+k+"/"+name]=v["alternate"]
        if p in ("P","H","R","L"):
            require(all(0<=a<b for a,b in v["token_spans"]),"Invalid token geometry")
    if p=="R":
        require(r["views"]["intact"].get("alternate")==r["views"]["split"].get("alternate"),
                "Changed spelling input")


def audit(local=False):
    plan,done = locked_sources(local)
    journal = OUT/"journal.jsonl.gz"
    require(sha_path(journal)==done["journal"]["sha256"] and
            set(plan["counts"])==set(ORDER)==set(done["panels"]),"Journal changed")
    log = iter(rows(journal))
    chain = done["lock"]
    retries = {r["id"]:r for r in rows(OCR)}
    maps = parameters()
    stats,variants,details = Counter(),{},{}
    for p in ORDER:
        path = SCORES/(p+".jsonl.gz")
        n = plan["counts"][p]
        size = plan["batches"][p]
        require(done["panels"][p]=={"count":n,"sha256":sha_path(path)},"Score file changed")
        outcomes = iter(rows(path))
        truth = evidence.pairs(p) if p!="L" else ((g,None) for g in stress_rows())
        secs = []
        seen = set()
        for i in range(0,n,size):
            job = next(log)
            block = list(islice(outcomes,size))
            name = f"{p}-{i//size:05d}"
            ids = [r["id"] for r in block]
            tag = {"shard":name,"count":len(ids),"id_sha256":sha(canonical(ids)),"previous":chain}
            require(job["tag"]==tag and len(ids)==min(n-i,size)==job["count"]
                    and evidence.packed_digest(block)==job["sha256"],"Broken shard "+name)
            if local:
                part = PRIVATE/"shards"/name
                require(part.with_suffix(".begin").read_bytes()==encode(tag)
                        and part.with_suffix(".json").read_bytes()==encode(job)
                        and sha_path(part.with_suffix(".jsonl.gz"))==job["sha256"],"Local shard drift")
            chain = sha(encode(job))
            for r in block:
                g,old = next(truth)
                validate(p,g,old,r,retries,maps,variants,stats)
            seen.update(ids)
            secs.append(job["seconds"])
            stats["shards"]+=1
            stats["on_ac"]+=int(bool(job["power"] and job["power"][0]))
            for key in ("peak_allocated_mib","peak_reserved_mib"):
                stats[key]=max(stats[key],job[key])
        require(len(seen)==n and next(truth,None) is None and next(outcomes,None) is None,"Wrong census")
        details[p]={"records":n,"shards":len(secs),"scoring_seconds":math.fsum(secs)}
    diagnostic = read(OUT/"derived.json")["model_side_only"]
    require(not retries and next(log,None) is None and chain==done["end"]
            and stats["shards"]==done["journal"]["count"] and len(variants)==diagnostic["internal_inputs"]
            and sha(canonical(variants))==diagnostic["commitment"],"Invalid terminal ledger")
    return {"preregistration":PREREG,"panels":details,"chain":chain,"closed":sha_path(OUT/"closed.json"),
            "scoring_seconds":math.fsum(x["scoring_seconds"] for x in details.values()),**stats}


if __name__=="__main__":
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument("--local",action="store_true")
    print(audit(cli.parse_args().local))
