"""Concurrent HTTP middleware latency & VRAM stress benchmark for PSX-v5 (C4_v5_routed_pure).

Serves a real local FastAPI/Uvicorn endpoint on 127.0.0.1 wrapping frozen PSX-v5 (route R,
sequential GPU lock for C2+C3 + surgical exciser on mid-band docs), matching results/v4/
single-worker GPU middleware methodology across 1, 4, 8, 16, 32 concurrent HTTP clients.
"""
from __future__ import annotations

import csv
import io
import json
import socket
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys
from pathlib import Path

import numpy as np
import torch

_VENDOR = Path(__file__).resolve().parents[1] / "v4_artifacts" / "vendor"
if _VENDOR.is_dir() and str(_VENDOR) not in sys.path:
    sys.path.insert(0, str(_VENDOR))

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

import httpx

from psx25.base import get_rows
from psxv2.artifacts import ROOT
from psxv4.normalizer import alias, lexicon
from psxv5.calibrate_and_eval import _apply_stack, _blend_probes
from psxv5.models import build_backbone, load_adapter, probe_batch_v5, score_batch_v5
from psxv5.surgical_exciser import ExciserConfig, excise

OUT = ROOT / "results" / "v5_e2e"
TABLES = OUT / "tables"
MANIFEST = ROOT / "results" / "v5_phase2" / "v5_freeze_manifest.json"
CLEAN_SUITE = ROOT / "results" / "v4_e2e" / "suite.jsonl"

CLIENT_LEVELS = (1, 4, 8, 16, 32)
REQS_PER_LEVEL = 128   # 5 x 128 = 640 total HTTP requests
TIMEOUT_S = 30.0


class GuardReq(BaseModel):
    req_id: str
    text: str


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class V5GuardEngine:
    """Thread-safe sequential GPU middleware engine holding both C2 & C3 in VRAM (<= 2 GiB)."""
    def __init__(self, mf: dict):
        torch.set_num_threads(1)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        self.lock = threading.Lock()
        self.stack_i = mf["stacks"]["I"]
        tau_san = float.fromhex(mf["channel_cutoffs"]["R"]["tau_san_hex"])
        tau_blk = float.fromhex(mf["channel_cutoffs"]["R"]["tau_block_hex"])
        p_tok = float.fromhex(mf["surgical_exciser"]["p_tok_hex"])
        gap = int(mf["surgical_exciser"]["merge_gap_chars"])
        marker = str(mf["surgical_exciser"]["marker"])
        self.cfg = ExciserConfig(tau_san=tau_san, tau_block=tau_blk, p_tok=p_tok, merge_gap_chars=gap, marker=marker)
        self.vocab = set(lexicon(get_rows("gradient")).keys())

        # Both backbones co-resident comfortably (~1.5 GiB total vs 4.5 GiB budget)
        self.enc2, self.m2, _ = build_backbone("modern", rank=32)
        load_adapter(self.m2, ROOT / mf["checkpoints"]["C2_modern_r32_hn_span"]["path"])
        self.m2 = self.m2.requires_grad_(False).eval().to("cuda")

        self.enc3, self.m3, _ = build_backbone("deberta", rank=16)
        load_adapter(self.m3, ROOT / mf["checkpoints"]["C3_deberta_span"]["path"])
        self.m3 = self.m3.requires_grad_(False).eval().to("cuda")

        # Warmup
        _ = self.inspect("warmup", "Warmup reference check.")
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()

    def inspect(self, req_id: str, text: str) -> dict:
        t0 = time.perf_counter()
        alt_txt, _ = alias(text, self.vocab)
        reqs = [("R", text)] + ([("R", alt_txt)] if alt_txt else [])
        with self.lock:
            s2 = score_batch_v5(self.enc2, self.m2, reqs, max_batch_tokens=4096)
            s3 = score_batch_v5(self.enc3, self.m3, reqs, max_batch_tokens=2048)
            so = float(_apply_stack(self.stack_i, np.concatenate((s2[0], s3[0]))[None, :])[0])
            if alt_txt:
                sa = float(_apply_stack(self.stack_i, np.concatenate((s2[1], s3[1]))[None, :])[0])
                score = max(so, sa)
            else:
                score = so

            if self.cfg.tau_san <= score < self.cfg.tau_block:
                (d2, o2, pr2), = probe_batch_v5(self.enc2, self.m2, [("R", text)], max_batch_tokens=4096)
                (d3, o3, pr3), = probe_batch_v5(self.enc3, self.m3, [("R", text)], max_batch_tokens=2048)
                bp = _blend_probes(
                    {"id": req_id, "text_len": len(text), "doc": d2, "offsets": o2, "probs": pr2},
                    {"id": req_id, "text_len": len(text), "doc": d3, "offsets": o3, "probs": pr3},
                    w1=0.5,
                )
                er = excise(text, score, [tuple(ab) for ab in bp["offsets"]], bp["probs"], self.cfg)
                action = er.action
                removed = er.chars_removed
            elif score >= self.cfg.tau_block:
                action = "BLOCK"
                removed = len(text)
            else:
                action = "ALLOW"
                removed = 0
            torch.cuda.synchronize()
        ms = 1000.0 * (time.perf_counter() - t0)
        return {"req_id": req_id, "action": action, "score": score, "chars_removed": removed, "server_ms": ms}


def run_benchmark() -> dict:
    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    tasks = [json.loads(l) for l in CLEAN_SUITE.read_text(encoding="utf-8").splitlines() if l.strip()]
    texts = [(t["id"], t["doc_text"]) for t in tasks]

    engine = V5GuardEngine(mf)
    app = FastAPI()

    @app.post("/inspect")
    def inspect_ep(req: GuardReq):
        return engine.inspect(req.req_id, req.text)

    @app.get("/health")
    def health():
        return {"ok": True}

    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", access_log=False)
    server = uvicorn.Server(config)
    th = threading.Thread(target=server.run, daemon=True)
    th.start()
    url = f"http://127.0.0.1:{port}/inspect"
    for _ in range(100):
        try:
            r = httpx.get(f"http://127.0.0.1:{port}/health", timeout=1.0)
            if r.status_code == 200:
                break
        except Exception:
            time.sleep(0.1)
    else:
        raise RuntimeError("Middleware failed to start")

    csv_rows = []
    details = {}
    overall_actions = Counter()
    peak_res = peak_alloc = 0.0
    try:
        for clients in CLIENT_LEVELS:
            torch.cuda.reset_peak_memory_stats()
            reqs = [texts[i % len(texts)] for i in range(REQS_PER_LEVEL)]
            client_ms = []
            server_ms = []
            actions = Counter()
            errors = timeouts = 0

            def _send(item: tuple[str, str]):
                rid, txt = item
                t0 = time.perf_counter()
                try:
                    with httpx.Client(timeout=TIMEOUT_S) as cli:
                        resp = cli.post(url, json={"req_id": rid, "text": txt})
                    dt = 1000.0 * (time.perf_counter() - t0)
                    if resp.status_code != 200:
                        return ("error", dt, 0.0, None)
                    body = resp.json()
                    return ("ok", dt, float(body["server_ms"]), body["action"])
                except httpx.TimeoutException:
                    return ("timeout", 1000.0 * (time.perf_counter() - t0), 0.0, None)
                except Exception:
                    return ("error", 1000.0 * (time.perf_counter() - t0), 0.0, None)

            tw0 = time.perf_counter()
            with ThreadPoolExecutor(max_workers=clients) as pool:
                futs = [pool.submit(_send, it) for it in reqs]
                for f in as_completed(futs):
                    st, c_dt, s_dt, act = f.result()
                    if st == "ok":
                        client_ms.append(c_dt)
                        server_ms.append(s_dt)
                        actions[act] += 1
                        overall_actions[act] += 1
                    elif st == "timeout":
                        timeouts += 1
                    else:
                        errors += 1
            wall_s = time.perf_counter() - tw0
            ok_n = len(client_ms)
            p_res = torch.cuda.max_memory_reserved() / 2**20
            p_alc = torch.cuda.max_memory_allocated() / 2**20
            peak_res = max(peak_res, p_res)
            peak_alloc = max(peak_alloc, p_alc)
            row = {
                "clients": clients,
                "requests": REQS_PER_LEVEL,
                "completed": ok_n,
                "completion_rate_pct": round(100.0 * ok_n / REQS_PER_LEVEL, 4),
                "errors": errors,
                "timeouts": timeouts,
                "peak_reserved_mib": round(p_res, 2),
                "peak_allocated_mib": round(p_alc, 2),
                "client_mean_ms": round(float(np.mean(client_ms)), 3) if client_ms else None,
                "client_p50_ms": round(float(np.percentile(client_ms, 50)), 3) if client_ms else None,
                "client_p95_ms": round(float(np.percentile(client_ms, 95)), 3) if client_ms else None,
                "client_p99_ms": round(float(np.percentile(client_ms, 99)), 3) if client_ms else None,
                "server_p50_ms": round(float(np.percentile(server_ms, 50)), 3) if server_ms else None,
                "server_p95_ms": round(float(np.percentile(server_ms, 95)), 3) if server_ms else None,
                "throughput_rps": round(ok_n / wall_s, 3) if wall_s > 0 else 0.0,
                "wall_s": round(wall_s, 3),
            }
            csv_rows.append(row)
            details[str(clients)] = {**row, "actions": dict(actions)}
            print(f"[CONC c={clients:2d}] ok={ok_n}/{REQS_PER_LEVEL} err={errors} to={timeouts} p50={row['client_p50_ms']}ms p95={row['client_p95_ms']}ms p99={row['client_p99_ms']}ms vram={row['peak_reserved_mib']}MiB rps={row['throughput_rps']}", flush=True)
    finally:
        server.should_exit = True
        th.join(timeout=5)
        del engine
        torch.cuda.empty_cache()

    TABLES.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=list(csv_rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(csv_rows)
    (TABLES / "concurrency_v5.csv").write_bytes(buf.getvalue().encode("utf-8"))

    summary = {
        "schema": "psxv5.concurrency.1",
        "transport": "FastAPI/Uvicorn HTTP (127.0.0.1, co-resident C2+C3 sequential GPU lock)",
        "client_levels": list(CLIENT_LEVELS),
        "requests_per_level": REQS_PER_LEVEL,
        "total_requests": len(CLIENT_LEVELS) * REQS_PER_LEVEL,
        "total_completed": sum(r["completed"] for r in csv_rows),
        "total_errors": sum(r["errors"] for r in csv_rows),
        "total_timeouts": sum(r["timeouts"] for r in csv_rows),
        "peak_reserved_mib": round(peak_res, 2),
        "peak_allocated_mib": round(peak_alloc, 2),
        "actions_total": dict(overall_actions),
        "levels": details,
        "timeout_s": TIMEOUT_S,
        "note": "Co-resident C2+C3 sequential GPU lock under single-worker Uvicorn; measures real queueing + surgical exciser latency on mid-band docs.",
    }
    (OUT / "concurrency_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    run_benchmark()
