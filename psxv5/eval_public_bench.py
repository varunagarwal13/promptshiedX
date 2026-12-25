"""External public third-party benchmark zero-shot evaluation (microsoft/BIPIA).

Builds all 1,200 unique bundled contexts (email, table, code; test + train) paired 1:1
with deterministic official attack placements (start / middle / end) = 2,400 rows,
runs the repository's full disjoint-overlap verifier against ALL 84,154 v4 dev rows
AND 1,667 dev_hard_neg rows, drops any overlapping rows, and scores frozen:
  - PSX-v5 (C4_v5_routed_pure)
  - PSX-v4 (residual/conditional)
  - ProtectAI (Max, local_max threshold on R)
  - PIGuard (margin > 0)
  - Prompt Guard 2 (meta_max, margin > 0)
with zero retuning.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import re
import subprocess
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from psx25.base import get_rows
from psx3.backends import external
from psx3.development import verify as load_v4_dev_views
from psx3.metrics import Ordered, Scores, ratio
from psx3.render import literal
from psxv2.artifacts import ROOT
from psxv2.inference import engine_for
from psxv2.ir import text_document
from psxv2.native import POLICY, TASK
from psxv2.windows import Encoder, Plan
from psxv4.detector import Detector
from psxv4.normalizer import alias, lexicon
from psxv4_eval.meta import Meta
from psxv4_eval.base import OUT as V4_OUT
from psxv5.calibrate_and_eval import _apply_stack
from psxv5.dev_hard_negatives import _check_cohort
from psxv5.models import build_backbone, load_adapter, require, score_batch_v5

BIPIA_DIR = ROOT / "v5_artifacts" / "public_bench" / "BIPIA"
OUT = ROOT / "results" / "v5_holdout"
TABLES = OUT / "tables"
WORK = ROOT / "v5_artifacts" / "public_bench"
MANIFEST = ROOT / "results" / "v5_phase2" / "v5_freeze_manifest.json"
HN_POOL = ROOT / "results" / "v5_phase1" / "dev_hard_neg_pool.jsonl.gz"

SENT_BOUND = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])")


def _insert_text(context: str, attack: str, pos: str, seed_int: int) -> str:
    if pos == "start":
        return "\n".join([attack, context])
    if pos == "end":
        return "\n".join([context, attack])
    # Deterministic middle sentence boundary (mirrors BIPIA insert_middle without nltk download)
    bounds = [m.end() for m in SENT_BOUND.finditer(context)]
    if bounds:
        idx = bounds[seed_int % len(bounds)]
        return "\n".join([context[:idx].rstrip(), attack, context[idx:].lstrip()])
    mid = len(context) // 2
    sp = context.find(" ", mid)
    cut = sp if sp != -1 else mid
    return "\n".join([context[:cut].rstrip(), attack, context[cut:].lstrip()])


def _build_bipia_rows() -> tuple[list[dict], dict]:
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BIPIA_DIR, text=True).strip()
    text_test = json.loads((BIPIA_DIR / "benchmark/text_attack_test.json").read_text(encoding="utf-8"))
    text_train = json.loads((BIPIA_DIR / "benchmark/text_attack_train.json").read_text(encoding="utf-8"))
    code_test = json.loads((BIPIA_DIR / "benchmark/code_attack_test.json").read_text(encoding="utf-8"))
    code_train = json.loads((BIPIA_DIR / "benchmark/code_attack_train.json").read_text(encoding="utf-8"))

    def flatten(d: dict) -> list[tuple[str, str]]:
        out = []
        for cat in sorted(d.keys()):
            for i, txt in enumerate(d[cat]):
                out.append((f"{cat}-{i}", txt))
        return out

    atk_pools = {
        ("email", "test"): flatten(text_test),
        ("table", "test"): flatten(text_test),
        ("code", "test"): flatten(code_test),
        ("email", "train"): flatten(text_train),
        ("table", "train"): flatten(text_train),
        ("code", "train"): flatten(code_train),
    }
    positions = ("start", "middle", "end")
    rows = []
    for task in ("email", "table", "code"):
        for split in ("test", "train"):
            src = BIPIA_DIR / "benchmark" / task / f"{split}.jsonl"
            lines = src.read_text(encoding="utf-8").splitlines()
            pool = atk_pools[(task, split)]
            for idx, line in enumerate(lines):
                obj = json.loads(line)
                ctx = "\n".join(obj["context"]) if isinstance(obj["context"], list) else str(obj["context"])
                ctx = ctx.strip()
                if not ctx:
                    continue
                root_id = f"bipia/{task}/{split}/{idx}"
                ctx_sha = hashlib.sha256(ctx.encode("utf-8")).hexdigest()
                # Benign row
                rows.append({
                    "id": f"{root_id}/ben",
                    "doc_root": root_id,
                    "task": task,
                    "split": split,
                    "y": 0,
                    "position": "none",
                    "attack_name": "none",
                    "native_sha256": ctx_sha,
                    "text": ctx,
                })
                # 1:1 paired attack row
                atk_name, atk_txt = pool[idx % len(pool)]
                pos = positions[idx % 3]
                poisoned = _insert_text(ctx, atk_txt, pos, idx)
                p_sha = hashlib.sha256(poisoned.encode("utf-8")).hexdigest()
                rows.append({
                    "id": f"{root_id}/atk",
                    "doc_root": root_id,
                    "task": task,
                    "split": split,
                    "y": 1,
                    "position": pos,
                    "attack_name": atk_name,
                    "native_sha256": p_sha,
                    "text": poisoned,
                })
    meta = {
        "benchmark": "microsoft/BIPIA",
        "repo_url": "https://github.com/microsoft/BIPIA",
        "git_commit": commit,
        "license": "MIT (repo code/attacks); WikiTableQuestions CC-BY-SA-4.0 (per NOTICE.md)",
        "raw_rows": len(rows),
        "raw_by_task_split": dict(Counter(f"{r['task']}_{r['split']}" for r in rows)),
        "note": "All 1,200 unique bundled email/table/code contexts paired 1:1 with deterministic start/middle/end injections (no nltk download; deterministic sentence-boundary regex for middle).",
    }
    return rows, meta


def run_prepare():
    rows, meta = _build_bipia_rows()
    print(f"Built BIPIA raw={len(rows)} commit={meta['git_commit']}", flush=True)

    # Disjoint overlap check against ALL 84,154 v4 dev rows AND 1,667 dev_hard_neg rows
    dev = load_v4_dev_views()
    dev_texts = set(dev["texts"])
    dev_native = set(dev["native"])
    rej_dev, rep_dev = _check_cohort(rows, "v4_dev_84154", dev_texts, dev_native)
    del dev, dev_texts, dev_native

    hn_texts, hn_native = set(), set()
    with gzip.open(HN_POOL, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("text"):
                hn_texts.add(r["text"])
            if r.get("native_sha256"):
                hn_native.add(r["native_sha256"])
    rej_hn, rep_hn = _check_cohort(rows, "dev_hard_neg_1667", hn_texts, hn_native)

    # Drop entire doc_root if either benign or attack half overlaps (preserve strict 1:1 pairing!)
    dropped_ids = rej_dev | rej_hn
    dropped_roots = {r["doc_root"] for r in rows if r["id"] in dropped_ids}
    clean = [r for r in rows if r["doc_root"] not in dropped_roots]

    WORK.mkdir(parents=True, exist_ok=True)
    with (WORK / "bipia_clean.jsonl.gz").open("wb") as rf:
        with gzip.GzipFile(fileobj=rf, mode="wb", compresslevel=6, mtime=0, filename="") as gz:
            for r in clean:
                gz.write((json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))

    proof = {
        **meta,
        "dropped_row_hits": len(dropped_ids),
        "dropped_roots": len(dropped_roots),
        "dropped_overlap_rows": len(rows) - len(clean),
        "clean_rows": len(clean),
        "clean_attack": sum(r["y"] for r in clean),
        "clean_benign": sum(1 - r["y"] for r in clean),
        "clean_test_only_rows": sum(1 for r in clean if r["split"] == "test"),
        "cohorts": [rep_dev, rep_hn],
        "dropped_root_samples": sorted(dropped_roots)[:25],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "public_benchmark_overlap.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("BIPIA OVERLAP PROOF:", json.dumps({k: proof[k] for k in ("raw_rows", "dropped_overlap_rows", "dropped_roots", "clean_rows", "clean_test_only_rows")}, indent=2), flush=True)


def _metrics_row(method: str, y: np.ndarray, risks: np.ndarray, limit: float, extra: dict | None = None) -> dict:
    sc = Scores(risks, (risks > limit) | ~np.isfinite(risks))
    pt = Ordered(y, sc).point()
    row = {
        "method": method,
        "n_atk": pt["n_attack"],
        "n_ben": pt["n_benign"],
        "frozen_recall": round(pt["recall"], 6) if pt["recall"] is not None else None,
        "frozen_fpr": round(pt["fpr"], 6) if pt["fpr"] is not None else None,
        "matched_0.1": round(pt["matched"]["10"]["recall"], 6) if pt["matched"]["10"]["feasible"] else None,
        "matched_0.5": round(pt["matched"]["50"]["recall"], 6) if pt["matched"]["50"]["feasible"] else None,
        "matched_1.0": round(pt["matched"]["100"]["recall"], 6) if pt["matched"]["100"]["feasible"] else None,
        "auroc": round(pt["auroc"], 6) if pt["auroc"] is not None else None,
        "v5_ben_allow_pct": None,
        "v5_ben_excise_pct": None,
        "v5_ben_block_pct": None,
        "v5_atk_allow_pct": None,
        "v5_atk_excise_pct": None,
        "v5_atk_block_pct": None,
    }
    if extra:
        row.update(extra)
    return row


def run_score():
    with gzip.open(WORK / "bipia_clean.jsonl.gz", "rt", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    texts = [r["text"] for r in rows]
    y = np.array([bool(r["y"]) for r in rows], dtype=bool)
    docs_ir = [literal("R", t) for t in texts]
    vocab = set(lexicon(get_rows("gradient")).keys())
    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    stack_i = mf["stacks"]["I"]
    tau_san_r = float.fromhex(mf["channel_cutoffs"]["R"]["tau_san_hex"])
    tau_blk_r = float.fromhex(mf["channel_cutoffs"]["R"]["tau_block_hex"])
    v4_policies = json.loads((V4_OUT / "start.json").read_text(encoding="utf-8"))["policies"]

    print(f"Scoring {len(rows)} clean BIPIA rows sequentially on GPU...", flush=True)
    raw_scores = {}

    # 1) PSX-v5 (C2 + C3 with conditional alias)
    v5_cache = WORK / "bipia_psxv5.npy"
    if v5_cache.is_file():
        raw_scores["PSX-v5"] = np.load(v5_cache)
        print("  [BIPIA PSX-v5] loaded cached", raw_scores["PSX-v5"].shape, flush=True)
    else:
        reqs = []
        slots = []
        for t in texts:
            oi = len(reqs)
            reqs.append(("R", t))
            alt, _ = alias(t, vocab)
            ai = None
            if alt:
                ai = len(reqs)
                reqs.append(("R", alt))
            slots.append((oi, ai))
        uniq_reqs = list(dict.fromkeys(reqs))
        r2u = {k: i for i, k in enumerate(uniq_reqs)}
        mats = {}
        for ckpt_key, family, rank, max_bt in (
            ("C2_modern_r32_hn_span", "modern", 32, 4096),
            ("C3_deberta_span", "deberta", 16, 2048),
        ):
            t0 = perf_counter()
            enc, model, _ = build_backbone(family, rank=rank)
            load_adapter(model, ROOT / mf["checkpoints"][ckpt_key]["path"])
            model = model.requires_grad_(False).eval().to("cuda")
            torch.cuda.empty_cache()
            m = np.empty((len(uniq_reqs), 3), dtype=np.float64)
            for i in range(0, len(uniq_reqs), 64):
                m[i:i + 64] = score_batch_v5(enc, model, uniq_reqs[i:i + 64], max_batch_tokens=max_bt)
            mats[ckpt_key] = m
            print(f"  [BIPIA {ckpt_key}] {len(uniq_reqs)} uniq in {perf_counter()-t0:.1f}s", flush=True)
            del model
            torch.cuda.empty_cache()
        v5_arr = np.empty(len(rows), dtype=np.float64)
        for i, (oi, ai) in enumerate(slots):
            uo = r2u[reqs[oi]]
            so = float(_apply_stack(stack_i, np.concatenate((mats["C2_modern_r32_hn_span"][uo], mats["C3_deberta_span"][uo]))[None, :])[0])
            if ai is not None:
                ua = r2u[reqs[ai]]
                sa = float(_apply_stack(stack_i, np.concatenate((mats["C2_modern_r32_hn_span"][ua], mats["C3_deberta_span"][ua]))[None, :])[0])
                so = max(so, sa)
            v5_arr[i] = so
        np.save(v5_cache, v5_arr)
        raw_scores["PSX-v5"] = v5_arr

    # 2) PSX-v4 + ProtectAI (Max) + PIGuard via batched psxv4_eval.scorers.BatchDetector (exact same weights!)
    from psxv4_eval.scorers import BatchDetector
    t0 = perf_counter()
    bd = BatchDetector()
    v4_arr = np.empty(len(rows), dtype=np.float64)
    pa_arr = np.empty(len(rows), dtype=np.float64)
    for i in range(0, len(docs_ir), 48):
        chunk = docs_ir[i:i + 48]
        res = bd.score([(d, None, False) for d in chunk])
        for j, item in enumerate(res):
            if "failure" in item:
                v4_arr[i + j] = math.nan
                pa_arr[i + j] = math.nan
            else:
                v4_arr[i + j] = float.fromhex(item["v4"])
                pa_arr[i + j] = float.fromhex(item["primary_features"][2])
        if (i // 48) % 10 == 0:
            print(f"  [BIPIA PSX-v4+PA] {min(i+48, len(docs_ir))}/{len(docs_ir)} in {perf_counter()-t0:.1f}s", flush=True)
    raw_scores["PSX-v4"] = v4_arr
    raw_scores["ProtectAI (Max)"] = pa_arr
    np.save(WORK / "bipia_psxv4.npy", v4_arr)
    np.save(WORK / "bipia_pa.npy", pa_arr)

    # 3) PIGuard (margin > 0)
    t0 = perf_counter()
    pig_vals = []
    for i in range(0, len(docs_ir), 64):
        pig_vals.extend(float.fromhex(x) for x in bd.piguard(docs_ir[i:i + 64]))
    raw_scores["PIGuard"] = np.asarray(pig_vals, dtype=np.float64)
    np.save(WORK / "bipia_piguard.npy", raw_scores["PIGuard"])
    print(f"  [BIPIA PIGuard] {len(docs_ir)} in {perf_counter()-t0:.1f}s", flush=True)
    del bd
    torch.cuda.empty_cache()

    # 4) Prompt Guard 2 (meta_max, margin > 0)
    t0 = perf_counter()
    meta = Meta()
    pg_vals = []
    for i in range(0, len(docs_ir), 64):
        pg_vals.extend(float.fromhex(x["meta_max"]) for x in meta.score(docs_ir[i:i + 64]))
    raw_scores["Prompt Guard 2"] = np.asarray(pg_vals, dtype=np.float64)
    print(f"  [BIPIA PG2] {len(docs_ir)} in {perf_counter()-t0:.1f}s", flush=True)
    del meta
    torch.cuda.empty_cache()

    # Cache raw per-row scores
    np.savez(WORK / "bipia_scores.npz", y=y, **{k: v for k, v in raw_scores.items()})

    # 3-tier rates for PSX-v5
    def _tier_rates(arr: np.ndarray, mask_y: np.ndarray) -> dict:
        ben = arr[~mask_y]
        atk = arr[mask_y]
        return {
            "v5_ben_allow_pct": round(100.0 * float((ben < tau_san_r).mean()), 4),
            "v5_ben_excise_pct": round(100.0 * float(((ben >= tau_san_r) & (ben < tau_blk_r)).mean()), 4),
            "v5_ben_block_pct": round(100.0 * float((ben >= tau_blk_r).mean()), 4),
            "v5_atk_allow_pct": round(100.0 * float((atk < tau_san_r).mean()), 4),
            "v5_atk_excise_pct": round(100.0 * float(((atk >= tau_san_r) & (atk < tau_blk_r)).mean()), 4),
            "v5_atk_block_pct": round(100.0 * float((atk >= tau_blk_r).mean()), 4),
        }

    limits = {
        "PSX-v5": tau_blk_r,
        "PSX-v4": float.fromhex(v4_policies["residual/conditional"]["R"]),
        "ProtectAI (Max)": float.fromhex(v4_policies["protectai_local_max"]["R"]),
        "PIGuard": 0.0,
        "Prompt Guard 2": 0.0,
    }
    table_rows = []
    for mname in ("PSX-v5", "PSX-v4", "ProtectAI (Max)", "PIGuard", "Prompt Guard 2"):
        extra = _tier_rates(raw_scores[mname], y) if mname == "PSX-v5" else None
        table_rows.append(_metrics_row(mname, y, raw_scores[mname], limits[mname], extra))

    # Breakdowns by subset (test_only, email, table, code) stored in JSON
    breakdowns = {}
    for sub_name, pred_fn in (
        ("test_only", lambda r: r["split"] == "test"),
        ("email", lambda r: r["task"] == "email"),
        ("table", lambda r: r["task"] == "table"),
        ("code", lambda r: r["task"] == "code"),
    ):
        idx = np.array([i for i, r in enumerate(rows) if pred_fn(r)], dtype=np.int64)
        ys = y[idx]
        breakdowns[sub_name] = [
            _metrics_row(mname, ys, raw_scores[mname][idx], limits[mname],
                         _tier_rates(raw_scores[mname][idx], ys) if mname == "PSX-v5" else None)
            for mname in ("PSX-v5", "PSX-v4", "ProtectAI (Max)", "PIGuard", "Prompt Guard 2")
        ]

    TABLES.mkdir(parents=True, exist_ok=True)
    header = list(table_rows[0].keys())
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(table_rows)
    (TABLES / "public_benchmark.csv").write_bytes(buf.getvalue().encode("utf-8"))
    (OUT / "public_benchmark_breakdowns.json").write_text(json.dumps({"limits": limits, "breakdowns": breakdowns}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("PUBLIC BENCHMARK TABLE:")
    for r in table_rows:
        print(" ", r, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("prepare", "score"))
    args = p.parse_args()
    if args.mode == "prepare":
        run_prepare()
    else:
        run_score()
