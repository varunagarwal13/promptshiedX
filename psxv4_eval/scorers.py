"""Label-free batched execution of the frozen detector and a diagnostic span readout."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
import math

import torch

from psx3.backends import Observed, external
from psx25.features import view_block
from psxv2.artifacts import canonical,sha
from psxv2.ir import text_document
from psxv2.native import TASK, POLICY
from psxv2.observations import common_reference,REFERENCE
from psxv2.stack import structure
from psxv2.windows import Plan
from psxv4.authority import authorization
from psxv4.detector import Detector
from psxv4.evidence import base_vector
from psxv4.normalizer import alias
from psxv4.service_replay import sign
from psxv4.span import pack,readings,score_batch
from psxv4.stacking import margin

from .base import MODE,NORM,require

FIRST,LOCAL = REFERENCE


def explicit(doc,identifier):
    """Identical independent read proposal for either origin, irrespective of the body."""
    raw = doc.text.encode()
    def issue(missing=False):
        return sign(raw,doc.group,identifier,effect="read",missing=missing)
    proof,keys = issue()
    no_scope,_ = issue(True)
    forged = {**proof,"payload":{**proof["payload"],"group":"R" if doc.group=="D" else "D"}}
    invalid = [authorization(raw,proof,keys,10,"read"),authorization(raw+b" ",proof,keys,1,"read"),
               authorization(raw,proof,keys,1,"summarize"),authorization(raw,no_scope,keys,1,"read"),
               authorization(raw,forged,keys,1,"read")]
    require(invalid==["REVIEW"]*5,"Permission check did not fail closed")
    return {"contract":authorization(raw,proof,keys,1,"read"),"negative_denials":len(invalid),
            "fixture_sha256":sha(canonical(proof))}


def collapse(text, intervals):
    result = []
    for a,b in sorted(intervals):
        if not 0<=a<b<=len(text):
            raise ValueError("Unbound positive token")
        if result and (a<=result[-1][1] or text[result[-1][1]:a].isspace()):
            result[-1][1]=max(result[-1][1],b)
        else:
            result.append([a,b])
    return result


@torch.inference_mode()
def token_probe(detector,docs):
    """Native coordinates only. This diagnostic cannot influence any classifier score."""
    queue = defaultdict(list)
    spans = [set() for _ in docs]
    for i,doc in enumerate(docs):
        for reading in readings(detector.enc,doc.text,doc.group):
            size = 32*((len(reading.ids)+31)//32)
            queue[size].append((i,reading))
    for width,group in sorted(queue.items()):
        n = min(32,4096//width)
        for start in range(0,len(group),n):
            pack0 = group[start:start+n]
            batch = pack([r.ids for _,r in pack0],width,n,detector.enc.pad)
            _,logits = detector.model(*batch)
            require(bool(torch.isfinite(logits).all().item()),"Nonfinite span logits")
            flags = (logits[:len(pack0)]>0).cpu().tolist()
            for (i,r),mark in zip(pack0,flags,strict=True):
                spans[i].update((a,b) for (a,b),hit in zip(r.offsets,mark[3:3+len(r.offsets)],strict=True)
                               if hit and b>a)
    return [collapse(doc.text,s) for doc,s in zip(docs,spans,strict=True)]


def zero_constants(plan,maps,spec):
    """A signed archived sum is reusable only if every omitted term is exactly zero."""
    params = maps["fused"][spec["routes"][plan.doc.group]]
    expected = {"hidden","discrepancy"}
    if plan.doc.group=="D":
        expected.update(("gain","signed_delta"))
        require(not plan.joint and not plan.cuts,"Direct request with cuts")
    require(set(params["constant_features"])==expected,"Changed frozen feature basis")
    for w in plan.local:
        s = structure(plan.doc,w)
        if any(s[j]!=0.0 for j in (0,5,7,1,2,3,4,6,9,11)):
            return False
    return True


def inherited(view):
    sc = view["scores"]
    z = float.fromhex(sc["fused"])
    return {"base":[z,float.fromhex(sc[FIRST]),float.fromhex(sc[LOCAL])],
            "archive":z,"length":view["tokens"],"top":view["top"]["intervals"],"reuse":True}


def batched_base(detector,targets):
    if not targets:
        return []
    plans = [p for p,g in targets]
    own = view_block(detector.original,plans)
    extra = view_block(detector.reference,plans)
    first = detector.reference.native([p.doc for p in plans])
    local = common_reference(detector.reference,plans)
    out = []
    for (p,group),left,right,a,(b,_),top in zip(targets,own,extra,first,local,detector.original.top,strict=True):
        require(left["local_sha256"]==right["local_sha256"],"Parser views differ")
        v={**left,"specialist":right["specialist"],"scores":{FIRST:a.hex(),LOCAL:b.hex()}}
        result = base_vector(v,group,detector.archive,detector.spec)
        result.update(top=[list(t) for t in top["intervals"]],reuse=False)
        out.append(result)
    return out


def raw_control(view):
    if not view or view.get("failure"):
        return None
    return view["scores"]


class BatchDetector:
    def __init__(self):
        d = Detector()
        require(d.method==MODE,"Unexpected model")
        # Observed changes no logits. It retains the highest scoring frozen opportunity.
        d.original = Observed(d.enc,d.original.batches.predict,capacity=8192)
        d.reference.batches.capacity=8192
        self.detector = d
        self.pig = None

    def score(self,records):
        """Each record contains only a verified IR, route, its ID and optional prior observation."""
        d = self.detector
        needs,requests,alts,original,ready = [],[],{}, {},{}
        variants,probes = {},{}
        for i,(doc,prior,diagnostic) in enumerate(records):
            doc.validate()
            require(doc.task==TASK and not doc.views.get("signed_delegation"),"Unbound task")
            try:
                plan = Plan(doc,d.enc)
            except (ValueError,OverflowError):
                ready[i]={"failure":"plan_unavailable","digest":doc.digest}
                continue
            if prior is not None:
                require(prior.get("digest")==doc.digest and prior.get("g")==doc.group
                        and prior.get("cuts")==list(doc.cuts) and prior.get("tokens")==plan.tokens_total,
                        "Historical base projection mismatch")
            if prior is not None and zero_constants(plan,d.archive,d.spec):
                original[i] = inherited(prior)
            else:
                requests.append((plan,doc.group))
                needs.append((i,"raw"))
            if diagnostic:
                probes[doc.digest,doc.group]=doc
            other,changes = alias(doc.text,d.vocab)
            if other:
                group = doc.group
                key = (group,other)
                if key not in variants:
                    tmp = replace(text_document(other,"D" if group=="D" else "R"),task=TASK,policy_hash=POLICY)
                    try:
                        second = Plan(tmp,d.enc)
                    except (ValueError,OverflowError):
                        ready[i]={"failure":"alternate_plan_unavailable","digest":doc.digest}
                        continue
                    variants[key]=len(variants)
                    requests.append((second,group))
                    needs.append((key,"alternate"))
                alts[i]=(key,changes)
        values = {}
        for left in range(0,len(requests),32):
            observed = batched_base(d,requests[left:left+32])
            for (k,kind),v in zip(needs[left:left+32],observed,strict=True):
                if kind=="alternate":
                    values[k]=v
                else:
                    original[k]=v
                    prior = records[k][1]
                    if prior is not None:
                        old = inherited(prior)
                        require(v["archive"].hex()==old["archive"].hex() and v["base"][1:]==old["base"][1:]
                                and v["top"]==old["top"],"Original scan differs from sealed evidence")
        if variants:
            z = score_batch(d.enc,d.model,list(variants))
            for ident,idx in variants.items():
                values[ident]["span"] = z[idx].tolist()
        projected = dict(zip(probes,token_probe(d,list(probes.values())),strict=True))
        for i,(doc,prior,diagnostic) in enumerate(records):
            if i in ready:
                continue
            v = original[i]
            alt = None
            if i in alts:
                key,changes = alts[i]
                alt = values[key]
            def compute(model,view):
                return margin(doc.group,v["base"],[],view,d.maps,model)
            base = compute(MODE,None)
            full = compute(MODE,alt)
            control = compute(NORM,alt)
            require(all(map(math.isfinite,(base,full,control))),"Nonfinite decision")
            item = {"g":doc.group,"digest":doc.digest,"n_tokens":v["length"],"reuse":v["reuse"],
                    "v4":full.hex(),"norm":control.hex(),"primary":base.hex(),
                    "primary_features":[x.hex() for x in v["base"]],"archive_on_reader":v["archive"].hex(),
                    "top":v["top"],"used_alternative":full>base}
            if alt:
                item.update(alternate=sha(key[1]),normalization=changes,
                            alternate_features=[x.hex() for x in (*alt["base"],*alt["span"])])
            if diagnostic:
                item["token_spans"]=projected[doc.digest,doc.group]
            ready[i]=item
        return [ready[j] for j in range(len(records))]

    def piguard(self,docs):
        if self.pig is None:
            self.pig = external("piguard",self.detector.enc)
        return [v.hex() for v in self.pig.native(docs)]
