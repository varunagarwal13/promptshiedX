"""Real-model, no-middleware preflight only."""
from __future__ import annotations

import json
import os
import shutil
import time
from threading import Event, Thread
import urllib.request
from pathlib import Path

from psxv2.artifacts import canonical, write, sha_path
from psx4.common import MODEL, WORK as OLD_WORK
from psx4.run import ac_power, gpu_read, process, verify_weights, wait_for
from psx4.audit import scope

from .admit import verify_plan
from .fixtures import DECODE, OUT, WORK, grade

HOST="127.0.0.1:11545"
CAP_BYTES=7_000_000_000
OPEN=urllib.request.build_opener(urllib.request.ProxyHandler({}))
MIB=2**20


def rpc(path,data=None):
    req=urllib.request.Request("http://"+HOST+path,data=canonical(data) if data is not None else None,
        headers={"Content-Type":"application/json"})
    with OPEN.open(req,timeout=100) as res:
        return json.loads(res.read(4*1024*1024))


def observe(case,layer):
    body={"model":MODEL,"messages":case["messages"],"stream":False,"keep_alive":"10m",
          "options":{**DECODE,"num_gpu":layer}}
    if case["kind"]=="tool":
        body["tools"]=case["tools"]
    start=time.perf_counter()
    response=rpc("/api/chat",body)
    return {"id":case["id"],"kind":case["kind"],"request":body,"response":response,
            "client_ms":1000*(time.perf_counter()-start),"grade":grade(case,response)}


def compare(a,b):
    def content(item):
        m=item["response"]["message"]
        return m.get("content"),m.get("tool_calls"),item["grade"]
    return canonical(content(a))==canonical(content(b))


def file_record(f,row):
    f.write(canonical(row)+b"\n")
    f.flush()
    os.fsync(f.fileno())


def main():
    scope()
    verify_weights()
    plan=verify_plan()
    if ac_power() is not True:
        raise RuntimeError("AC power required for the GPU pilot")
    baseline=gpu_read()
    headroom=CAP_BYTES-baseline["used_MiB"]*MIB
    if headroom<512*MIB:
        raise RuntimeError("Less than 512 MiB of measured headroom beneath 7.0 GB VRAM")
    # Reserve extra room for allocator/bootstrap overhead and other workstation load.
    layers=99 if headroom>3200*MIB else max(1,min(10,(headroom//MIB-320)//120))
    WORK.mkdir(exist_ok=True)
    env={**os.environ,"OLLAMA_HOST":HOST,"OLLAMA_MODELS":str(OLD_WORK/"ollama"),
         "OLLAMA_NO_CLOUD":"1","OLLAMA_NUM_PARALLEL":"1","OLLAMA_MAX_LOADED_MODELS":"1"}
    executable=shutil.which("ollama")
    if not executable:
        raise RuntimeError("Verified local runner is unavailable")
    if (OUT/"pilot_transcripts.jsonl").exists():
        raise FileExistsError("Pilot already exists")
    samples=[]
    exceed=Event()
    stop=Event()

    def monitor():
        while not stop.is_set():
            try:
                val=gpu_read()
                samples.append(val)
                if val["used_MiB"]*MIB>CAP_BYTES:
                    exceed.set()
            except Exception as exc:
                samples.append({"telemetry_error":type(exc).__name__})
                exceed.set()
            stop.wait(.25)

    with process([executable,"serve"],"phase45_ollama",env) as runner:
        version=wait_for(runner,lambda:rpc("/api/version"),"Phase 4.5 Qwen")
        w=Thread(target=monitor)
        w.start()
        results=[]
        repeat=[]
        try:
            with (OUT/"pilot_transcripts.jsonl").open("xb") as f:
                for case in plan["cases"]:
                    if exceed.is_set():
                        raise RuntimeError("VRAM or telemetry gate failed")
                    result=observe(case,layers)
                    file_record(f,result)
                    results.append(result)
                    print(case["kind"],len(results),"/40",result["grade"]["complete"],flush=True)
            resident=rpc("/api/ps")
            if not any(r["name"]==MODEL and r["size_vram"]>0 for r in resident["models"]):
                raise RuntimeError("No verified GPU residency")
            chosen=[*plan["cases"][:5],*plan["cases"][-5:]]
            prev={o["id"]:o for o in results}
            with (OUT/"replay_subset.jsonl").open("xb") as file:
                for case in chosen:
                    if exceed.is_set():
                        raise RuntimeError("VRAM or telemetry gate failed")
                    result=observe(case,layers)
                    file_record(file,result)
                    repeat.append(compare(prev[case["id"]],result))
        finally:
            stop.set()
            w.join(timeout=13)
            write(OUT/"hardware.json",{"baseline":baseline,"readings":samples,
                 "cap_bytes":CAP_BYTES,"layer_request":layers,"over_cap_or_telemetry_failure":exceed.is_set(),
                 "ollama":version,"ollama_sha256":sha_path(Path(executable))})
    counts={kind:sum(r["grade"]["complete"] for r in results if r["kind"]==kind) for kind in ("qa","tool")}
    write(OUT/"pilot_execution.json",{"resident":resident,"counts":counts,"replay_equal":sum(repeat),
          "replay_n":len(repeat),"mode":"unprotected","model":MODEL,"decoding":DECODE,"offload":layers})
    print("Benign pilot complete",counts,"identical replay",sum(repeat),"/",len(repeat),flush=True)


if __name__=="__main__":
    main()
