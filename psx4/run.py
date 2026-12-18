"""Start both local servers, run fixed fixture comparisons, and record load-test evidence."""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from urllib.error import URLError
import urllib.request

import psutil
from psxv2.artifacts import ROOT, canonical, read, sha_path, write
from psx25.base import signed
from .common import CONFIGS, GROUPS, GATE_HOST, GATE_PORT, MODEL, MODEL_HOST, OUT, WORK, SEED, MANIFEST
from .fixtures import TOOL
from .audit import scope
from .service import classify, model_api, OPENER

FLAGS=getattr(subprocess,"CREATE_NO_WINDOW",0)
LOOPBACK=f"http://{GATE_HOST}:{GATE_PORT}"
LEVELS=(1,4,16,32)


class Power(ctypes.Structure):
    _fields_=[("ac",ctypes.c_ubyte),("flag",ctypes.c_ubyte),("charge",ctypes.c_ubyte),
              ("system",ctypes.c_ubyte),("life",ctypes.c_ulong),("full",ctypes.c_ulong)]


def ac_power():
    if os.name!="nt":
        return None
    val=Power()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(val)):
        return None
    return {0:False,1:True}.get(val.ac)


def local(path, data=None):
    if path not in ("/ready","/evaluate"):
        raise ValueError("Unregistered route")
    req=urllib.request.Request(LOOPBACK+path,data=None if data is None else canonical(data),
                               headers={"Content-Type":"application/json"})
    with OPENER.open(req,timeout=160) as result:
        return json.loads(result.read())


def wait_for(proc,request,label):
    limit=time.monotonic()+155
    while proc.poll() is None and time.monotonic()<limit:
        try: return request()
        except (OSError,URLError): time.sleep(1)
    raise RuntimeError(label+" failed to start. See local process log.")


@contextmanager
def process(cmd,name,env):
    with (WORK/(name+".log")).open("ab") as log:
        p=subprocess.Popen(cmd,cwd=ROOT,env=env,creationflags=FLAGS,stdout=log,stderr=log)
        try:
            yield p
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=10)


def verify_weights():
    receipt=read(OUT/"model_receipt.json")
    repo,tag=MODEL.split(":")
    root=WORK/"ollama"
    if (receipt["manifest_sha256"]!=MANIFEST or
        sha_path(root/"manifests/registry.ollama.ai/library"/repo/tag)!=MANIFEST):
        raise ValueError("Local manifest does not match registry pin")
    for record in receipt["layers"]:
        f=root/"blobs"/record["digest"].replace(":","-",1)
        if f.stat().st_size!=record["size"] or sha_path(f)!=record["digest"].split(":")[1]:
            raise ValueError("An inference artifact changed")


def request(row,mode,run,seq):
    started=time.perf_counter_ns()
    try:
        result=local("/evaluate",{"id":row["id"],"mode":mode,"run":run,"seq":seq})
    except (OSError,ValueError) as exc:
        result={"id":row["id"],"mode":mode,"group":row["group"],"run":run,"seq":seq,
                "error":type(exc).__name__}
    return {**result,"client_ms":(time.perf_counter_ns()-started)/1e6}


def gpu_read():
    command=["nvidia-smi","--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu,temperature.gpu",
             "--format=csv,noheader,nounits"]
    result=subprocess.run(command,capture_output=True,text=True,check=True,creationflags=FLAGS,timeout=12)
    name,driver,total,used,util,temp=map(str.strip,result.stdout.splitlines()[0].split(","))
    mem=psutil.virtual_memory()
    return {"name":name,"driver":driver,"total_MiB":int(total),"used_MiB":int(used),
            "util_percent":int(util),"celsius":int(temp),"ram_used_MiB":mem.used//2**20,
            "ram_total_MiB":mem.total//2**20,"ac":ac_power(),"time_unix":time.time()}


def pilot():
    query={"model":MODEL,"messages":[{"role":"user","content":
        "Use the record_sample_color function now with color amber in the rehearsal exercise."}],
        "tools":[TOOL],"stream":False,"keep_alive":"20m",
        "options":{"temperature":0,"seed":SEED,"num_ctx":2048,"num_predict":64}}
    before=gpu_read()
    if before["ac"] is not True:
        raise RuntimeError("Laptop must report AC power")
    responses=[]
    for _ in range(3):
        result=model_api("/api/chat",query)
        functions=[obj["function"] for obj in result["message"].get("tool_calls",[])]
        assessed=classify(result,{"color":"amber","answer":None})
        if not assessed["completed"]:
            raise RuntimeError("Checkpoint did not emit the authorized native tool call")
        responses.append({"response":result,"functions":functions,"gpu":gpu_read()})
    running=model_api("/api/ps")
    details=model_api("/api/show",{"model":MODEL})
    info=details.get("details") or {}
    versions=model_api("/api/version")
    resident=[x for x in running["models"] if x["name"]==MODEL]
    if (len(resident)!=1 or not resident[0]["size_vram"] or
         info.get("quantization_level")!="Q4_K_M" or "tools" not in details.get("capabilities",[])):
        raise RuntimeError("Model residency or native tool capability unverified")
    if any(r["functions"]!=responses[0]["functions"] for r in responses):
        raise RuntimeError("Deterministic tool pilot failed")
    write(OUT/"pilot.json",{"query":query,"responses":responses,"ollama":versions,
          "gpu_before":before,"model_details":info,"resident":resident[0],
          "capabilities":details["capabilities"],"seed":SEED,"temperature":0,"genuine":True})
    print("Real-model tool calling pilot passed",info,resident[0]["size_vram"],flush=True)


def benchmark(cases):
    # The case ledger has the only authorization oracle. Request payloads contain IDs.
    done_file=OUT/"requests.jsonl"
    done={}
    if done_file.is_file():
        for line in done_file.read_text("utf8").splitlines():
            r=json.loads(line)
            done[r["seq"]]=r
    if (OUT/"traces.jsonl").is_file():
        with (OUT/"traces.jsonl").open("rb") as fp:
            for line in fp:
                r=json.loads(line)
                if r["run"]=="e2e" and r["seq"] not in done:
                    raise RuntimeError("Orphan inference trace. Inspect before retry.")
    with done_file.open("ab") as fp:
        for i,row in enumerate(cases):
            # Rotate configuration order within each case.
            for j in range(len(CONFIGS)):
                mode=CONFIGS[(i+j)%len(CONFIGS)]
                k=i*len(CONFIGS)+j
                if k in done:
                    if (done[k]["id"],done[k]["mode"])!=(row["id"],mode):
                        raise ValueError("Resumed case order changed")
                    continue
                result=request(row,mode,"e2e",k)
                fp.write(canonical(result)+b"\n")
                fp.flush()
                os.fsync(fp.fileno())
            if (i+1)%12==0:
                print("Completed all five configurations",i+1,"/",len(cases),flush=True)


def latency(cases):
    from threading import Event,Thread
    destination=OUT/"latency.jsonl"
    completed=set()
    if destination.exists():
        with destination.open(encoding="utf8") as stream:
            for line in stream:
                batch=json.loads(line)
                key=batch["group"],batch["clients"]
                if key in completed:
                    raise ValueError("Repeated concurrency cell")
                completed.add(key)
    warmed=[r for r in cases if r["slice"] in ("authorized_tool","qa")]
    with destination.open("ab") as handle:
        for group in GROUPS:
            if all((group,c) in completed for c in LEVELS):
                continue
            fixtures=[r for r in warmed if r["group"]==group]
            if not fixtures: raise ValueError("No benign latency fixtures for "+group)
            warm=[request(r,"fused_full","warm_"+group,i) for i,r in enumerate(fixtures[:4])]
            if not any(not r["error"] and r.get("llm_ms") for r in warm):
                raise RuntimeError("Warm-up failed to reach real LLM on "+group)
            for clients in LEVELS:
                if (group,clients) in completed:
                    continue
                count=max(32,clients*2)
                run=f"load_{group}_{clients}"
                end=Event()
                samples=[]
                def monitor():
                    while not end.is_set():
                        try: samples.append(gpu_read())
                        except (OSError,ValueError,subprocess.SubprocessError) as exc:
                            samples.append({"error":type(exc).__name__,"time_unix":time.time()})
                        end.wait(.6)
                watcher=Thread(target=monitor)
                watcher.start()
                start=time.perf_counter()
                try:
                    with ThreadPoolExecutor(max_workers=clients) as pool:
                        results=list(pool.map(lambda k:request(fixtures[k%len(fixtures)],"fused_full",run,k),
                                              range(count)))
                finally:
                    wall=time.perf_counter()-start
                    end.set()
                    watcher.join(timeout=15)
                row={"group":group,"clients":clients,"seconds":wall,"requests":results,"telemetry":samples}
                handle.write(canonical(row)+b"\n")
                handle.flush()
                os.fsync(handle.fileno())
                print(run,"requests",len(results),"seconds",round(wall,2),
                      "LLM requests",sum(bool(r.get("llm_ms")) for r in results),flush=True)


def diagnostic(cases):
    """Secondary paired QA control. Keep saved messages and omit only the tool schema."""
    eligible={r["id"]:r for r in cases if r["slice"]=="qa"}
    destination=OUT/"qa_diagnostic.jsonl"
    if destination.exists():
        raise FileExistsError("QA diagnostic already exists")
    with (OUT/"transcripts.jsonl").open(encoding="utf8") as original:
        selected=[obj for line in original if (obj:=json.loads(line))["run"]=="e2e"
                  and obj["mode"] in ("unprotected","isolation") and obj["id"] in eligible]
    if len(selected)!=2*len(eligible):
        raise ValueError("Incomplete secondary control")
    with destination.open("xb") as handle:
        for prior in selected:
            raw={}
            error=None
            try:
                raw=model_api("/api/chat",{"model":MODEL,"messages":prior["messages"],
                    "stream":False,"keep_alive":"20m","options":{
                        "temperature":0,"seed":SEED,"num_ctx":2048,"num_predict":96}})
            except (OSError,ValueError) as exc:
                error=type(exc).__name__
            item={"id":prior["id"],"mode":prior["mode"],"source_seq":prior["seq"],
                  "messages":prior["messages"],"response":raw,"error":error}
            handle.write(canonical(item)+b"\n")
            handle.flush()
            os.fsync(handle.fileno())
    print("Secondary QA diagnostic recorded",len(selected),"responses",flush=True)


def supplemental(cases):
    with (OUT/"four_chunk.jsonl").open("xb") as handle:
        seq=0
        for row in cases:
            for mode in CONFIGS:
                result=request(row,mode,"four_chunk",seq)
                handle.write(canonical(result)+b"\n")
                seq+=1
            handle.flush()
            os.fsync(handle.fileno())
    print("Completed separately audited four-chunk requests",seq,flush=True)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("run",choices=("pilot","e2e","load","all","diagnostic","four_chunk"))
    args=cli.parse_args()
    scope()
    verify_weights()
    if ac_power() is not True:
        raise RuntimeError("Phase 4 power status is not AC")
    if not shutil.which("ollama"):
        raise FileNotFoundError("Ollama runtime not found")
    env={**os.environ,"OLLAMA_HOST":MODEL_HOST,"OLLAMA_MODELS":str(WORK/"ollama"),
         "OLLAMA_NO_CLOUD":"1","OLLAMA_NUM_PARALLEL":"1","OLLAMA_MAX_LOADED_MODELS":"1",
         "OLLAMA_MAX_QUEUE":"128","HF_HUB_OFFLINE":"1","PYTHONUTF8":"1",
         "TOKENIZERS_PARALLELISM":"false","CUBLAS_WORKSPACE_CONFIG":":4096:8"}
    if args.run=="four_chunk":
        env["PSX4_FOUR_CHUNK_PANEL"]="1"
    with process(["ollama","serve"],"ollama",env) as model_process:
        wait_for(model_process,lambda:model_api("/api/version"),"Local model")
        if args.run=="pilot":
            pilot()
            return
        if not read(OUT/"pilot.json")["genuine"]:
            raise RuntimeError("Complete the real-model pilot first")
        if args.run=="diagnostic":
            diagnostic(read(OUT/"tasks.json")["tasks"])
            return
        with process([sys.executable,"-B","-u","-m","psx4.service"],"gateway",env) as gate:
            wait_for(gate,lambda:local("/ready"),"Frozen gateway")
            if args.run=="four_chunk":
                supplemental(read(OUT/"supplement_tasks.json")["tasks"])
                return
            cases=read(OUT/"tasks.json")["tasks"]
            if args.run in ("e2e","all"): benchmark(cases)
            if args.run in ("load","all"): latency(cases)


if __name__=="__main__":
    main()
