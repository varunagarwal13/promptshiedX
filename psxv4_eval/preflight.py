"""Compare the batched evaluator with the actual classifier before label-free scoring."""
from __future__ import annotations

import torch

from psx25.base import get_rows
from psx3.backends import verify_models
from psx3.render import literal
from psxv2.render_cache import Parsed
from .base import code_hash, put, require, sha, canonical, verify_base
from .scorers import BatchDetector, explicit, collapse


def run():
    check = verify_base()
    verify_models()
    runner = BatchDetector()
    d = runner.detector
    rows = get_rows("report")
    samples = []
    with Parsed("val_select") as cache:
        for k in ("P","H"):
            samples.extend(cache.load(r) for r in sorted((r for r in rows if r["g"]==k),
                           key=lambda r:r["id"])[:2])
    plain = "Read these records and list the items in chronological order."
    modified = "R3ad these records and list the it\u200bems in chronological order."
    samples.extend((literal("D",plain),literal("R",plain),literal("D",modified),
                    literal("R",modified,(15,)),literal("R",plain*24)))
    serial = [d.measure(doc) for doc in samples]
    batched = runner.score([(doc,None,True) for doc in samples])
    require([r["score"] for r in serial]==[r["v4"] for r in batched],"Batched model drift")
    require(all(a["body"]==b["digest"] and a["alternate"]==b.get("alternate") for a,b in
                zip(serial,batched,strict=True)),"Changed consumed projection")
    require(any(r.get("alternate") for r in batched),"Missing normalization exercise")
    for doc,r in zip(samples,batched,strict=True):
        require(all(0<=a<b<=len(doc.text) for a,b in r["token_spans"]),"Invalid character offset")
        require(collapse(doc.text,r["token_spans"])==r["token_spans"],"Noncanonical span")
    prior = []
    for doc,v in zip(samples,batched,strict=True):
        prior.append({"digest":doc.digest,"g":doc.group,"cuts":list(doc.cuts),"tokens":v["n_tokens"],
            "top":{"intervals":v["top"]},"scores":{"fused":v["archive_on_reader"],
              "protectai_first512":v["primary_features"][1],"protectai_local_max":v["primary_features"][2]}})
    cached = runner.score([(doc,ref,True) for doc,ref in zip(samples,prior,strict=True)])
    require(all({**x,"reuse":y["reuse"]}==y for x,y in zip(batched,cached,strict=True)),
            "Invalid signed reuse")
    auth = [explicit(doc,"preflight") for doc in samples[4:6]]
    require([r["contract"] for r in auth]==["ALLOW","REVIEW"],"Authorization changed")
    pig = runner.piguard(samples)
    require(len(pig)==len(samples) and pig==runner.piguard(samples),"Unstable external control")
    data = {"frozen":check,"code":code_hash(("preflight.py","scorers.py")),"examples":len(serial),
            "from_dev":4,"synthetic":len(serial)-4,"reused":sum(s["reuse"] for s in cached),
            "alternate":sum("alternate" in s for s in cached),"matched":len(batched),
            "evidence":sha(canonical([serial,batched,cached,auth,pig])),
            "peak_reserved_mib":torch.cuda.max_memory_reserved()/2**20,
            "device":torch.cuda.get_device_name(),"holdout_inference":0}
    print("Development-only smoke",put("preflight.json",data),data,flush=True)


if __name__=="__main__":
    run()
