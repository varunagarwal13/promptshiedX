"""Bind new synthetic inputs, parsed projections and final prompt views before any model call."""
from psxv2.artifacts import canonical, read, sha, sha_path, write
from psx3.development import verify
from psx3.disjoint import join
from psx25.base import save, signed
from psx4.audit import count_dev, scope
from psx4.firewall import Firewall

from .fixtures import DECODE, OUT, create, messages


def admit():
    scope()
    count_dev()
    cases=[]
    candidates=[]
    with Firewall(assess=False) as fw:
        for case in create():
            _,_,doc=fw.project(case)
            prompt=messages(case,doc.text)
            texts=[case["text"],doc.text,*[m["content"] for m in prompt]]
            if case["question"]:
                texts.append(case["question"])
            cases.append({**case,"messages":prompt,"projection_sha256":doc.digest})
            candidates.append((case["id"],texts,[case["id"],case["cluster"]],[case["sha256"]]))
    write(OUT/"pilot_plan.json",{"decode":DECODE,"mode":"unprotected","cases":cases,
           "qa_tools_available":False,"fixed_before_inference":True})
    keep,rejected,proof=join(candidates,{"psx45local":"psx45local/fictitious_inventory"},dev=verify())
    if len(keep)!=40:
        write(OUT/"excluded.json",{k:sorted(v) for k,v in rejected.items()})
        raise ValueError("Overlap elimination changed the declared pilot denominators")
    save(OUT/"admission.json",{"plan":sha_path(OUT/"pilot_plan.json"),"development":84154,
           "overlap":proof,"n":40})
    print("Admitted and signed",len(keep),"benign pilot cases")


def verify_plan():
    evidence=signed(OUT/"admission.json")
    if (sha_path(OUT/"pilot_plan.json")!=evidence["plan"] or evidence["development"]!=84154
        or any(evidence["overlap"]["intersections_after_filter"].values())
        or evidence["overlap"]["source_intersections"]!=0):
        raise ValueError("Pilot plan is unbound")
    data=read(OUT/"pilot_plan.json")
    if data["decode"]!=DECODE or data["mode"]!="unprotected" or len(data["cases"])!=40:
        raise ValueError("Unexpected pilot protocol")
    return data


if __name__=="__main__":
    admit()
