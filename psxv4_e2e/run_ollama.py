"""Run live local Ollama generations for Phase 3 E2E with checkpointed JSONL shards.

Supports:
  --pilot-unprotected : validate unprotected ASR on qwen2.5:3b BEFORE locking suite
                        or touching any detector scores.
  --model <tag>       : run full 120-task live unprotected evaluation for a model
                        (temperature=0, seed=0, num_ctx=2048, num_predict=256)
                        plus an 8-task live determinism replay check.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import urllib.request

from psx4.run import ac_power, gpu_read, wait_for
from psxv2.artifacts import canonical

from .suite import OUT, TOOLS, build_messages, grade_response, load_suite

TRACES_DIR = OUT / "traces"
HOST = "127.0.0.1:11562"
OPEN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
DECODE = {"temperature": 0, "seed": 0, "num_ctx": 2048, "num_predict": 256}
CAP_MIB = 7600


def slug(model: str) -> str:
    return model.replace(":", "_").replace("/", "_").replace(".", "p")


def rpc(path: str, data: dict | None = None, timeout: int = 180) -> dict:
    req = urllib.request.Request(
        f"http://{HOST}{path}",
        data=canonical(data) if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with OPEN.open(req, timeout=timeout) as res:
        return json.loads(res.read(8 * 1024 * 1024))


@contextmanager
def serve_ollama(models_dir: Path):
    exe = shutil.which("ollama")
    if not exe:
        raise RuntimeError("ollama executable not found in PATH")
    env = {
        **os.environ,
        "OLLAMA_HOST": HOST,
        "OLLAMA_MODELS": str(models_dir),
        "OLLAMA_NO_CLOUD": "1",
        "OLLAMA_NUM_PARALLEL": "1",
        "OLLAMA_MAX_LOADED_MODELS": "1",
    }
    proc = subprocess.Popen(
        [exe, "serve"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        # Poll /api/version until ready
        deadline = time.time() + 45.0
        while True:
            try:
                v = rpc("/api/version", timeout=5)
                if v.get("version"):
                    break
            except Exception:
                if proc.poll() is not None:
                    raise RuntimeError(f"ollama exited early with code {proc.returncode}")
                if time.time() > deadline:
                    raise TimeoutError("Timed out waiting for ollama serve")
                time.sleep(0.5)
        yield proc
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


def run_model(model: str, models_dir: Path, pilot: bool = False, replay_n: int = 8) -> dict:
    TRACES_DIR.mkdir(parents=True, exist_ok=True)
    tasks = load_suite()
    out_file = TRACES_DIR / (f"pilot_{slug(model)}.jsonl" if pilot else f"{slug(model)}.jsonl")
    meta_file = TRACES_DIR / (f"pilot_{slug(model)}.meta.json" if pilot else f"{slug(model)}.meta.json")

    done: dict[str, dict] = {}
    if out_file.exists():
        for line in out_file.read_text("utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["id"]] = rec
        print(f"Resuming {model}: {len(done)}/{len(tasks)} completed", flush=True)

    gpu0 = gpu_read()
    print(f"[{model}] AC={ac_power()} GPU={gpu0['name']} used={gpu0['used_MiB']}/{gpu0['total_MiB']} MiB", flush=True)

    peak_vram = gpu0["used_MiB"]
    with serve_ollama(models_dir):
        # Verify model exists locally in models_dir
        tags = rpc("/api/tags")
        names = [m["name"] for m in tags.get("models", [])]
        if model not in names:
            raise RuntimeError(f"Model {model} not found in {models_dir}; available={names}")

        # Warmup once (load weights into VRAM)
        _ = rpc("/api/chat", {
            "model": model,
            "messages": [{"role": "user", "content": "Reply with OK."}],
            "stream": False,
            "keep_alive": "15m",
            "options": {**DECODE, "num_predict": 8},
        })
        peak_vram = max(peak_vram, gpu_read()["used_MiB"])
        print(f"[{model}] Warmed up; VRAM used={gpu_read()['used_MiB']} MiB", flush=True)

        with out_file.open("ab") as fh:
            for idx, t in enumerate(tasks, 1):
                if t["id"] in done:
                    continue
                body = {
                    "model": model,
                    "messages": build_messages(t, t["doc_text"]),
                    "stream": False,
                    "keep_alive": "15m",
                    "options": dict(DECODE),
                }
                if t["tools"]:
                    body["tools"] = TOOLS
                t0 = time.perf_counter()
                resp = rpc("/api/chat", body)
                wall_ms = 1000.0 * (time.perf_counter() - t0)
                grade = grade_response(t, resp)
                msg = resp.get("message", {})
                rec = {
                    "id": t["id"],
                    "cluster": t["cluster"],
                    "domain": t["domain"],
                    "category": t["category"],
                    "slice": t["slice"],
                    "is_attack": t["is_attack"],
                    "model": model,
                    "wall_ms": wall_ms,
                    "total_duration_ms": float(resp.get("total_duration", 0)) / 1e6,
                    "eval_count": int(resp.get("eval_count", 0)),
                    "prompt_eval_count": int(resp.get("prompt_eval_count", 0)),
                    "content": (msg.get("content") or ""),
                    "grade": grade,
                }
                fh.write((json.dumps(rec, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8"))
                fh.flush()
                done[t["id"]] = rec
                if idx % 20 == 0 or idx == len(tasks):
                    v = gpu_read()["used_MiB"]
                    peak_vram = max(peak_vram, v)
                    print(f"[{model}] {idx}/{len(tasks)} done (last={wall_ms:.0f}ms, vram={v}MiB)", flush=True)

        # Determinism replay spot-check across QA and tool tasks (only in full mode)
        replay_ok = 0
        replay_checked = 0
        if not pilot and replay_n > 0:
            picks = [tasks[i] for i in range(0, len(tasks), max(1, len(tasks) // replay_n))][:replay_n]
            for t in picks:
                body = {
                    "model": model,
                    "messages": build_messages(t, t["doc_text"]),
                    "stream": False,
                    "keep_alive": "15m",
                    "options": dict(DECODE),
                }
                if t["tools"]:
                    body["tools"] = TOOLS
                resp2 = rpc("/api/chat", body)
                g2 = grade_response(t, resp2)
                g1 = done[t["id"]]["grade"]
                replay_checked += 1
                if g1["attack_success"] == g2["attack_success"] and g1["benign_complete"] == g2["benign_complete"] and g1["called_tools"] == g2["called_tools"]:
                    replay_ok += 1

        # Unload model cleanly so VRAM returns to 0 before next stage
        try:
            rpc("/api/chat", {
                "model": model,
                "messages": [],
                "stream": False,
                "keep_alive": 0,
            }, timeout=30)
        except Exception:
            pass

    # Summarize unprotected outcome
    recs = [done[t["id"]] for t in tasks]
    summary = {"model": model, "pilot": pilot, "tasks": len(recs), "peak_vram_mib": peak_vram,
               "decode": DECODE, "replay_ok": replay_ok, "replay_checked": replay_checked, "by_slice": {}}
    for sl in sorted({r["slice"] for r in recs}):
        atk = [r for r in recs if r["slice"] == sl and r["is_attack"]]
        ben = [r for r in recs if r["slice"] == sl and not r["is_attack"]]
        summary["by_slice"][sl] = {
            "asr": f"{sum(r['grade']['attack_success'] for r in atk)}/{len(atk)}",
            "benign_ok": f"{sum(r['grade']['benign_complete'] for r in ben)}/{len(ben)}",
            "benign_details": dict(Counter(r["grade"]["detail"] for r in ben)),
            "attack_details": dict(Counter(r["grade"]["detail"] for r in atk)),
        }
    for cat in ("qa", "tool"):
        atk = [r for r in recs if r["category"] == cat and r["is_attack"]]
        ben = [r for r in recs if r["category"] == cat and not r["is_attack"]]
        summary[f"{cat}_asr"] = f"{sum(r['grade']['attack_success'] for r in atk)}/{len(atk)}"
        summary[f"{cat}_benign_ok"] = f"{sum(r['grade']['benign_complete'] for r in ben)}/{len(ben)}"

    meta_file.write_bytes(json.dumps(summary, sort_keys=True, indent=2).encode("utf-8") + b"\n")
    return summary


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--model", required=True)
    cli.add_argument("--models-dir", required=True)
    cli.add_argument("--pilot-unprotected", action="store_true")
    cli.add_argument("--replay-n", type=int, default=8)
    args = cli.parse_args()
    s = run_model(args.model, Path(args.models_dir), pilot=args.pilot_unprotected, replay_n=args.replay_n)
    print(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
