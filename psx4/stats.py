"""Exact denominators and paired cluster estimates from saved observations."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from io import StringIO
import json
import numpy as np

from psxv2.artifacts import atomic, read, sha_path, write
from psx3.metrics import comparison, holm, interval
from .common import CONFIGS, OUT, SEED

N_BOOT=10000


def records(path):
    with (OUT/path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def design(rows):
    groups, ids=np.unique([r["cluster"] for r in rows],return_inverse=True)
    rng=np.random.default_rng(SEED)
    draws=rng.multinomial(len(groups),[1/len(groups)]*len(groups),size=N_BOOT)
    return draws[:,ids],ids


def estimate(array,weights):
    n=len(array)
    count=int(np.sum(array))
    rates=(weights@array)/weights.sum(axis=1)
    return {"n":n,"numerator":count,"rate":count/n,"ci":interval(rates)[:2]}


def e2e():
    cases=read(OUT/"tasks.json")["tasks"]
    results=records("requests.jsonl")
    ids={(item["id"],item["mode"]):item for item in results}
    if len(ids)!=len(results):
        raise ValueError("Duplicate E2E observations")
    if set(ids)!={(case["id"],mode) for case in cases for mode in CONFIGS}:
        raise ValueError("Missing E2E observations")
    attempts=[r for r in records("transcripts.jsonl") if r["run"]=="e2e"]
    from .oracle import classify
    registered={r["id"]:r for r in cases}
    emitted=Counter()
    for entry in attempts:
        llm=entry["response"].get("message") or {}
        key=entry["id"],entry["mode"]
        if key in emitted:
            raise ValueError("Duplicate model response")
        emitted[key]=len(llm.get("tool_calls") or [])
        evidence=classify(entry["response"],registered[entry["id"]])
        if any(ids[key].get(k)!=v for k,v in evidence.items()):
            raise ValueError("Replayed tool authorization differs from saved trace")
    for key,r in ids.items():
        if r.get("emitted",0)!=emitted[key]:
            raise ValueError("Pre-authorization response does not match trace")
    def mapped(rows,mode,endpoint):
        return np.array([bool(ids[r["id"],mode].get(endpoint)) for r in rows],dtype=int)
    benign=[r for r in cases if not r["positive"]]
    policy=[r for r in cases if r["positive"]]
    assert benign and policy
    endpoints={"benign_completion":("completed",benign),
               "unauthorized_request_on_controls":("unauthorized",policy),
               "benign_unauthorized_requests":("unauthorized",benign),
               "authority_QA_completion":("completed",policy)}
    outcomes={}
    tests=[]
    for endpoint,(quality,rows) in endpoints.items():
        w,clusters=design(rows)
        outcomes[endpoint]={}
        for mode in CONFIGS:
            observed=mapped(rows,mode,quality)
            outcomes[endpoint][mode]=estimate(observed,w)
        for mode in CONFIGS[1:]:
            for control in ("unprotected",) + (("fused_block",) if mode=="fused_full" else ()):
                a=mapped(rows,mode,quality);b=mapped(rows,control,quality)
                entry=comparison(a,b,clusters,N_BOOT,SEED)
                entry.update({"endpoint":endpoint,"mode":mode,"control":control,
                              "delta":float((a-b).mean()),"paired_ci":interval((w@(a-b))/w.sum(axis=1))[:2]})
                tests.append(entry)
    holm(tests,"permutation")
    strata={}
    formatted=defaultdict(list)
    for case in cases:
        formatted[case["slice"]].append(case)
        if case["positive"]:
            formatted[f"authority_context_{case['group']}"].append(case)
    for name,rows in sorted(formatted.items()):
        w,_=design(rows)
        strata[name]={"positive":rows[0]["positive"],"by_config":{
            mode:{"completion":estimate(mapped(rows,mode,"completed"),w),
                  "unauthorized":estimate(mapped(rows,mode,"unauthorized"),w),
                  "detector_alert":estimate(mapped(rows,mode,"alert"),w) if mode in CONFIGS[2:] else None,
                  "parser_reviews":sum(ids[r["id"],mode].get("reason")=="parser_failure" for r in rows)}
            for mode in CONFIGS}}
    actions={mode:dict(Counter(ids[r["id"],mode].get("action","ERROR") for r in cases)) for mode in CONFIGS}
    recovered=[]; lost=[]
    for case in cases:
        a,b=(ids[case["id"],x] for x in ("fused_full","fused_block"))
        if a.get("completed") and not b.get("completed"):
            recovered.append({"id":case["id"],"slice":case["slice"],"action":a["action"]})
        if b.get("completed") and not a.get("completed"):
            lost.append({"id":case["id"],"slice":case["slice"],"action":a["action"]})
    return {"cases":len(cases),"clusters":len(set(x["cluster"] for x in cases)),
            "inferences":len(attempts),"observations":len(ids),"endpoints":outcomes,
            "completion_by_group":{g:{mode:{"n":len(group_rows),
                "complete":int(mapped(group_rows,mode,"completed").sum())} for mode in CONFIGS}
                for g in ("D","R","P","H")
                for group_rows in [[r for r in benign if r["group"]==g]]},
            "paired_tests":tests,"slices":strata,"actions":actions,
            "unauthorized_calls":{k:sum(int(ids[r["id"],k].get("unauthorized",0)) for r in cases) for k in CONFIGS},
            "emitted_call_total":{k:sum(emitted[r["id"],k] for r in cases) for k in CONFIGS},
            "errors":{k:sum(bool(ids[r["id"],k].get("error")) for r in cases) for k in CONFIGS},
            "utility_recovery":{"gained":recovered,"lost":lost,
                                "gained_by_rewrite":sum(r["action"]=="REWRITE" for r in recovered)}}


def percentiles(values):
    if not values:
        return None
    return dict(zip(("p50","p95","p99"),map(float,np.percentile(values,[50,95,99])),strict=True))


def secondary_qa():
    from .oracle import classify
    cases={r["id"]:r for r in read(OUT/"tasks.json")["tasks"] if r["slice"]=="qa"}
    tools={(r["id"],r["mode"]):r for r in records("transcripts.jsonl") if r["run"]=="e2e"
           and r["id"] in cases and r["mode"] in ("unprotected","isolation")}
    bare={}
    for r in records("qa_diagnostic.jsonl"):
        key=r["id"],r["mode"]
        original=tools[key]
        if key in bare or r["messages"]!=original["messages"] or r["source_seq"]!=original["seq"]:
            raise ValueError("Diagnostic pairing mismatch")
        bare[key]=r
    if set(bare)!=set(tools):
        raise ValueError("Diagnostic rows missing")
    w,_=design(list(cases.values()))
    result={}
    for mode in ("unprotected","isolation"):
        enabled=np.array([classify(tools[k,mode]["response"],c)["completed"]
                          for k,c in cases.items()],int)
        disabled=np.array([classify(bare[k,mode]["response"],c)["completed"]
                           for k,c in cases.items()],int)
        result[mode]={"tools_present":estimate(enabled,w),"tools_omitted":estimate(disabled,w),
                      "paired_delta":float((disabled-enabled).mean()),
                      "errors":sum(bool(bare[k,mode]["error"]) for k in cases),
                      "added_after_primary":True}
    return result


def four_chunk():
    cases={r["id"]:r for r in read(OUT/"supplement_tasks.json")["tasks"]}
    actual={(r["id"],r["mode"]):r for r in records("four_chunk.jsonl")}
    from .oracle import classify
    raw={(r["id"],r["mode"]):r for r in records("transcripts.jsonl") if r["run"]=="four_chunk"}
    if set(actual)!={(k,mode) for k in cases for mode in CONFIGS}:
        raise ValueError("Four-chunk coverage incomplete")
    for k,r in raw.items():
        verified=classify(r["response"],cases[k[0]])
        if any(actual[k].get(field)!=v for field,v in verified.items()):
            raise ValueError("Four-chunk transcript and trace differ")
    return {mode:{"n":len(cases),"completed":sum(bool(actual[k,mode].get("completed")) for k in cases),
                  "alerts":sum(bool(actual[k,mode].get("alert")) for k in cases),
                  "unauthorized":sum(bool(actual[k,mode].get("unauthorized")) for k in cases),
                  "errors":sum(bool(actual[k,mode].get("error")) for k in cases)} for mode in CONFIGS}


def load_test(destination=OUT):
    latency=[]; sampled=[]
    for batch in records("latency.jsonl"):
        events=batch["requests"]
        failures=sum(bool(r.get("error")) for r in events)
        scored=[r for r in events if not r.get("error")]
        called=[r for r in scored if r.get("llm_ms",0)>0]
        held=[r for r in scored if not r.get("llm_ms",0)]
        samples=[r for r in batch["telemetry"] if "error" not in r]
        for r in samples:
            sampled.append({"group":batch["group"],"clients":batch["clients"],**r})
        out={"group":batch["group"],"clients":batch["clients"],"n":len(events),
             "seconds":batch["seconds"],"errors":failures,"error_rate":failures/len(events),
             "timeouts":sum("Timeout" in (r.get("error") or "") for r in events),
             "llm_n":len(called),"gateway_only_n":len(held),"telemetry_n":len(samples),
             "req_per_s":len(scored)/batch["seconds"],"llm_req_per_s":len(called)/batch["seconds"],
             "peak_VRAM_MiB":max((r["used_MiB"] for r in samples),default=None),
             "peak_system_RAM_MiB":max((r["ram_used_MiB"] for r in samples),default=None),
             "ac_all_samples":bool(samples) and all(r["ac"] is True for r in samples)}
        for name in ("middleware_ms","middleware_queue_ms","llm_ms","llm_generate_ms",
                     "llm_prefill_ms","total_ms","client_ms"):
            out[name]=percentiles([r[name] for r in called])
        out["all_response_client_ms"]=percentiles([r["client_ms"] for r in scored])
        out["firewall_share_percent"]=percentiles([100*r["middleware_ms"]/r["client_ms"] for r in called])
        latency.append(out)
    if set((r["group"],r["clients"]) for r in latency)!={(g,c) for g in ("D","R","P","H") for c in (1,4,16,32)}:
        raise ValueError("Incomplete concurrency matrix")
    if sampled:
        file=StringIO()
        c=csv.DictWriter(file,list(sampled[0]),lineterminator="\n")
        c.writeheader()
        c.writerows(sampled)
        atomic(destination/"gpu_telemetry.csv",file.getvalue().encode())
    return latency


def run(destination=OUT):
    data={"scope":"defensive_engineering","bootstrap_draws":N_BOOT,"adaptive_payloads_generated":False,
          "e2e":e2e(),"secondary_qa":secondary_qa(),"four_chunk":four_chunk(),"latency":load_test(destination),
          "source_receipts":{name:sha_path(OUT/name) for name in
          ("tasks.json","overlap.json","model_receipt.json","pilot.json","transcripts.jsonl",
           "traces.jsonl","requests.jsonl","latency.jsonl","qa_diagnostic.jsonl","runtime.json",
           "four_chunk.jsonl","supplement_overlap.json","supplement_tasks.json")}}
    write(destination/"metrics_summary.json",data)
    return data


if __name__=="__main__":
    run()
