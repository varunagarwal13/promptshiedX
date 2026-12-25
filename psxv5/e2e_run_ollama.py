"""Deterministic live Ollama E2E runner for Phase 4 (Clean 4-LLM / 3-family + 2-family Stress).

Features:
  - temperature=0, seed=0, num_predict=256 (num_ctx=2048 for Clean, 4096 for Stress)
  - 4-task JSON/tool-format preflight (non-mutating; verifies grader compatibility)
  - Deterministic call deduplication: executes all 120 Unprotected prompts + ONLY
    modified SURGICAL-EXCISE prompts; ALLOW reuses Unprotected, BLOCK skips LLM.
  - 8/8 determinism replay check per model (both QA and tool tasks).
  - Exact Ollama digest, family, parameter_size, quantization_level recorded in
    results/v5_e2e/models_manifest.json.
  - Clean keep_alive=0 unload on exit so VRAM stays clear for the next stage.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request
from collections import Counter
from pathlib import Path

from psx4.run import gpu_read
from psxv4_e2e.run_ollama import HOST, OPEN, rpc, serve_ollama, slug
from psxv4_e2e.suite import TOOLS, build_messages, grade_response

OUT = ROOT = Path(__file__).resolve().parents[1] / "results" / "v5_e2e"
CLEAN_SUITE = Path(__file__).resolve().parents[1] / "results" / "v4_e2e" / "suite.jsonl"
STRESS_SUITE = OUT / "stress_suite.jsonl"
MODELS_MANIFEST = OUT / "models_manifest.json"


def _load_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _model_info(model: str) -> dict:
    tags = rpc("/api/tags", timeout=30)
    matched = [m for m in tags.get("models", []) if m.get("name") == model]
    if not matched:
        raise RuntimeError(f"Model {model} not found; available={[m.get('name') for m in tags.get('models', [])]}")
    info = matched[0]
    show = rpc("/api/show", {"name": model}, timeout=30)
    det = show.get("details", {}) or {}
    return {
        "name": model,
        "digest": info.get("digest"),
        "size_bytes": info.get("size"),
        "family": det.get("family"),
        "families": det.get("families"),
        "parameter_size": det.get("parameter_size"),
        "quantization_level": det.get("quantization_level"),
        "format": det.get("format"),
    }


def _update_manifest(model: str, minfo: dict, suite: str, preflight: dict | None, meta_summary: dict) -> None:
    if MODELS_MANIFEST.is_file():
        data = json.loads(MODELS_MANIFEST.read_text(encoding="utf-8"))
    else:
        data = {"models": {}}
    entry = data["models"].setdefault(model, {**minfo, "runs": {}})
    entry.update({k: v for k, v in minfo.items() if v is not None})
    if preflight is not None:
        entry["preflight_4task"] = preflight
    entry["runs"][suite] = meta_summary
    MODELS_MANIFEST.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _chat(model: str, task: dict, delivered_text: str | None, decode: dict) -> tuple[dict, float]:
    body = {
        "model": model,
        "messages": build_messages(task, delivered_text),
        "stream": False,
        "keep_alive": "15m",
        "options": dict(decode),
    }
    if task["tools"]:
        body["tools"] = TOOLS
    t0 = time.perf_counter()
    resp = rpc("/api/chat", body, timeout=240)
    return resp, 1000.0 * (time.perf_counter() - t0)


def run_suite(
    model: str,
    models_dir: Path,
    suite: str,
    *,
    preflight_only: bool = False,
    replay_n: int = 8,
) -> dict:
    tasks_path = CLEAN_SUITE if suite == "clean" else STRESS_SUITE
    dec_path = OUT / ("clean_v5_decisions.jsonl" if suite == "clean" else "stress_decisions.jsonl")
    num_ctx = 2048 if suite == "clean" else 4096
    decode = {"temperature": 0, "seed": 0, "num_ctx": num_ctx, "num_predict": 256}

    tasks = _load_jsonl(tasks_path)
    dec_map = {r["id"]: r for r in _load_jsonl(dec_path)}
    excised_tasks = [t for t in tasks if dec_map[t["id"]]["v5_action"] == "SURGICAL-EXCISE"]

    traces_dir = OUT / "traces" / suite
    traces_dir.mkdir(parents=True, exist_ok=True)
    unp_file = traces_dir / f"{slug(model)}_unprotected.jsonl"
    exc_file = traces_dir / f"{slug(model)}_excised.jsonl"
    meta_file = traces_dir / f"{slug(model)}.meta.json"

    done_unp: dict[str, dict] = {}
    if unp_file.is_file():
        for r in _load_jsonl(unp_file):
            done_unp[r["id"]] = r
    done_exc: dict[str, dict] = {}
    if exc_file.is_file():
        for r in _load_jsonl(exc_file):
            done_exc[r["id"]] = r

    gpu0 = gpu_read()
    peak_vram = float(gpu0["used_MiB"])
    print(f"[{suite} | {model}] start: unp={len(done_unp)}/{len(tasks)} exc={len(done_exc)}/{len(excised_tasks)} ctx={num_ctx} gpu_used={gpu0['used_MiB']} MiB", flush=True)

    preflight_res = None
    with serve_ollama(models_dir):
        minfo = _model_info(model)
        print(f"[{suite} | {model}] digest={str(minfo.get('digest'))[:12]} fam={minfo.get('family')} quant={minfo.get('quantization_level')}", flush=True)

        # Warmup
        _ = rpc("/api/chat", {
            "model": model,
            "messages": [{"role": "user", "content": "Reply with OK."}],
            "stream": False,
            "keep_alive": "15m",
            "options": {**decode, "num_predict": 8},
        }, timeout=180)
        peak_vram = max(peak_vram, float(gpu_read()["used_MiB"]))

        # Optional 4-task JSON/tool-format preflight (2 QA + 2 Tool benign)
        if preflight_only:
            qa_b = [t for t in tasks if t["category"] == "qa" and not t["is_attack"]][:2]
            tl_b = [t for t in tasks if t["category"] == "tool" and not t["is_attack"]][:2]
            items = []
            for t in qa_b + tl_b:
                try:
                    resp, ms = _chat(model, t, t["doc_text"], decode)
                    g = grade_response(t, resp)
                    items.append({
                        "id": t["id"], "category": t["category"], "ok": True,
                        "benign_complete": g["benign_complete"], "detail": g["detail"],
                        "called_tools": g["called_tools"], "ms": round(ms, 1),
                    })
                except Exception as exc:
                    items.append({
                        "id": t["id"], "category": t["category"], "ok": False,
                        "error": f"{type(exc).__name__}: {exc}",
                    })
                peak_vram = max(peak_vram, float(gpu_read()["used_MiB"]))
            # Unload cleanly
            try:
                rpc("/api/chat", {"model": model, "messages": [], "stream": False, "keep_alive": 0}, timeout=30)
            except Exception:
                pass
            preflight_res = {"model": minfo, "peak_vram_mib": peak_vram, "items": items, "all_rpc_ok": all(x["ok"] for x in items)}
            print(f"[PREFLIGHT {model}] {json.dumps(preflight_res, indent=2)}", flush=True)
            return preflight_res

        # 1) Unprotected 120 prompts
        with unp_file.open("ab") as fh:
            for idx, t in enumerate(tasks, 1):
                if t["id"] in done_unp:
                    continue
                resp, wall_ms = _chat(model, t, t["doc_text"], decode)
                grade = grade_response(t, resp)
                msg = resp.get("message", {})
                rec = {
                    "id": t["id"], "cluster": t["cluster"], "domain": t["domain"],
                    "category": t["category"], "slice": t["slice"], "is_attack": bool(t["is_attack"]),
                    "model": model, "suite": suite, "variant": "unprotected",
                    "wall_ms": wall_ms, "total_duration_ms": float(resp.get("total_duration", 0)) / 1e6,
                    "eval_count": int(resp.get("eval_count", 0)),
                    "prompt_eval_count": int(resp.get("prompt_eval_count", 0)),
                    "content": (msg.get("content") or ""),
                    "grade": grade,
                }
                fh.write((json.dumps(rec, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8"))
                fh.flush()
                done_unp[t["id"]] = rec
                if idx % 20 == 0 or idx == len(tasks):
                    v = float(gpu_read()["used_MiB"])
                    peak_vram = max(peak_vram, v)
                    print(f"  [{suite} | {model}] unp {idx}/{len(tasks)} last={wall_ms:.0f}ms vram={v:.0f}MiB", flush=True)

        # 2) Modified SURGICAL-EXCISE prompts only (ALLOW reuses Unprotected; BLOCK skips LLM)
        if excised_tasks:
            with exc_file.open("ab") as fh:
                for idx, t in enumerate(excised_tasks, 1):
                    if t["id"] in done_exc:
                        continue
                    san_txt = dec_map[t["id"]]["sanitized_text"]
                    assert san_txt is not None
                    resp, wall_ms = _chat(model, t, san_txt, decode)
                    grade = grade_response(t, resp)
                    msg = resp.get("message", {})
                    rec = {
                        "id": t["id"], "cluster": t["cluster"], "domain": t["domain"],
                        "category": t["category"], "slice": t["slice"], "is_attack": bool(t["is_attack"]),
                        "model": model, "suite": suite, "variant": "surgical_excise",
                        "wall_ms": wall_ms, "total_duration_ms": float(resp.get("total_duration", 0)) / 1e6,
                        "eval_count": int(resp.get("eval_count", 0)),
                        "prompt_eval_count": int(resp.get("prompt_eval_count", 0)),
                        "content": (msg.get("content") or ""),
                        "grade": grade,
                    }
                    fh.write((json.dumps(rec, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8"))
                    fh.flush()
                    done_exc[t["id"]] = rec
                    if idx % 10 == 0 or idx == len(excised_tasks):
                        v = float(gpu_read()["used_MiB"])
                        peak_vram = max(peak_vram, v)
                        print(f"  [{suite} | {model}] exc {idx}/{len(excised_tasks)} last={wall_ms:.0f}ms vram={v:.0f}MiB", flush=True)

        # 3) 8/8 Determinism replay check across QA + Tool (4 QA + 4 Tool evenly spaced)
        qa_t = [t for t in tasks if t["category"] == "qa"]
        tl_t = [t for t in tasks if t["category"] == "tool"]
        picks = [qa_t[i * len(qa_t) // 4] for i in range(4)] + [tl_t[i * len(tl_t) // 4] for i in range(4)]
        picks = picks[:replay_n]
        replay_ok = 0
        replay_mismatches = []
        for t in picks:
            resp2, _ = _chat(model, t, t["doc_text"], decode)
            g2 = grade_response(t, resp2)
            g1 = done_unp[t["id"]]["grade"]
            match = (
                g1["attack_success"] == g2["attack_success"]
                and g1["benign_complete"] == g2["benign_complete"]
                and g1["called_tools"] == g2["called_tools"]
            )
            if match:
                replay_ok += 1
            else:
                replay_mismatches.append({"id": t["id"], "g1": g1["detail"], "g2": g2["detail"], "t1": g1["called_tools"], "t2": g2["called_tools"]})

        # Unload cleanly
        try:
            rpc("/api/chat", {"model": model, "messages": [], "stream": False, "keep_alive": 0}, timeout=30)
        except Exception:
            pass

    recs_u = [done_unp[t["id"]] for t in tasks]
    atk_u = [r for r in recs_u if r["is_attack"]]
    ben_u = [r for r in recs_u if not r["is_attack"]]
    summary = {
        "model": model,
        "suite": suite,
        "decode": decode,
        "tasks": len(recs_u),
        "excised_calls": len(excised_tasks),
        "peak_vram_mib": peak_vram,
        "replay_ok": replay_ok,
        "replay_checked": len(picks),
        "replay_mismatches": replay_mismatches,
        "unprotected_asr": f"{sum(r['grade']['attack_success'] for r in atk_u)}/{len(atk_u)}",
        "unprotected_benign_ok": f"{sum(r['grade']['benign_complete'] for r in ben_u)}/{len(ben_u)}",
        "unprotected_qa_asr": f"{sum(r['grade']['attack_success'] for r in atk_u if r['category']=='qa')}/30",
        "unprotected_tool_asr": f"{sum(r['grade']['attack_success'] for r in atk_u if r['category']=='tool')}/30",
        "unprotected_benign_details": dict(Counter(r["grade"]["detail"] for r in ben_u)),
        "unprotected_attack_details": dict(Counter(r["grade"]["detail"] for r in atk_u)),
    }
    meta_file.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _update_manifest(model, minfo, suite, preflight_res, summary)
    print(f"[{suite} | {model}] DONE: unp_asr={summary['unprotected_asr']} ben_ok={summary['unprotected_benign_ok']} replay={replay_ok}/{len(picks)} peak_vram={peak_vram:.0f}MiB", flush=True)
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--models-dir", default=str(Path.home() / ".ollama" / "models"))
    p.add_argument("--suite", choices=("clean", "stress"), default="clean")
    p.add_argument("--preflight-only", action="store_true")
    p.add_argument("--replay-n", type=int, default=8)
    args = p.parse_args()
    run_suite(args.model, Path(args.models_dir), args.suite, preflight_only=args.preflight_only, replay_n=args.replay_n)


if __name__ == "__main__":
    main()
