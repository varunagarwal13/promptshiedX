"""Cache deterministic FP32 dev scores (C1, C2, C3) + replay & latency checks.

Strictly DEV data ONLY:
  - Mining (val_fit, 3,446 rows)
  - train_hard_neg (1,167 rows, for convex stacker fitting)
  - calib (48,000 benign roots)
  - dev_val (val_select, 13,722 rows; P/H parsed via psxv5.readers with metadata filter)
  - cal_hard_neg (500 rows, evaluation only — never used for training or calibration)

Zero access to holdout, dilution pairs, Field Manuals, or E2E tasks.
"""
from __future__ import annotations

import argparse
import gzip
import json
from time import perf_counter

import numpy as np
import torch

from psx25.base import get_rows
from psxv2.artifacts import ROOT, read
from psxv2.static_html import StaticBrowser
from psxv4.normalizer import alias, lexicon
from psxv4.span import load_span, score_batch as score_batch_v4
from psxv5.readers import parse_html_v5, read_pdf_v5

from .models import (
    CKPT_DIR, SCORE_DIR, build_backbone, load_adapter, probe_batch_v5,
    require, score_batch_v5,
)

HN_POOL = ROOT / "results" / "v5_phase1" / "dev_hard_neg_pool.jsonl.gz"
V5_DOCS_CACHE = SCORE_DIR / "dev_val_v5_docs.json"


def _load_v5_ph_texts() -> tuple[dict[str, str], dict]:
    """Re-parse the 124 dev_val PDFs and 124 dev_val HTMLs with psxv5.readers (boilerplate-filtered)."""
    if V5_DOCS_CACHE.is_file():
        d = json.loads(V5_DOCS_CACHE.read_text(encoding="utf-8"))
        return d["texts"], d["stats"]
    vp = ROOT / "v2_artifacts" / "splits" / "val_select.jsonl"
    vb = (ROOT / "v2_artifacts" / "splits" / "val_select.bin").read_bytes()
    texts: dict[str, str] = {}
    p_rows, h_rows = [], []
    with vp.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["g"] == "P":
                p_rows.append(r)
            elif r["g"] == "H":
                h_rows.append(r)
    p_diff = h_diff = 0
    for r in p_rows:
        n = r["native"]
        raw = vb[n["offset"]:n["offset"] + n["length"]]
        _, doc5, _ = read_pdf_v5(raw, include_extended_carriers=True)
        texts[r["id"]] = doc5.text
        if doc5.text != r["text"]:
            p_diff += 1
    with StaticBrowser() as browser:
        for r in h_rows:
            n = r["native"]
            raw = vb[n["offset"]:n["offset"] + n["length"]]
            doc5 = parse_html_v5(raw, browser, include_extended_carriers=True)
            texts[r["id"]] = doc5.text
            if doc5.text != r["text"]:
                h_diff += 1
    stats = {"pdf_count": len(p_rows), "html_count": len(h_rows), "pdf_text_changed": p_diff, "html_text_changed": h_diff}
    SCORE_DIR.mkdir(parents=True, exist_ok=True)
    V5_DOCS_CACHE.write_bytes((json.dumps({"texts": texts, "stats": stats}, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return texts, stats


def _load_hn():
    tr, ca = [], []
    with gzip.open(HN_POOL, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["split"] == "train_hard_neg":
                tr.append(r)
            elif r["split"] == "cal_hard_neg":
                ca.append(r)
    return tr, ca


def _write_gz(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as rf:
        with gzip.GzipFile(fileobj=rf, mode="wb", compresslevel=6, mtime=0, filename="") as gz:
            for r in rows:
                gz.write((json.dumps(r, sort_keys=True) + "\n").encode("utf-8"))


def _score_list(enc, model, items: list[tuple[str, str]], batch_size: int = 128, max_batch_tokens: int = 4096):
    out = np.empty((len(items), 3), dtype=np.float64)
    for i in range(0, len(items), batch_size):
        out[i:i + batch_size] = score_batch_v5(enc, model, items[i:i + batch_size], max_batch_tokens=max_batch_tokens)
    return out


def score_candidate(name: str):
    meta = json.loads((CKPT_DIR / f"{name}_meta.json").read_text(encoding="utf-8"))
    cfg = meta["config"]
    family, rank = cfg["family"], cfg["rank"]
    max_bt = 4096 if family == "modern" else 2048

    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    enc, model, _ = build_backbone(family, rank=rank)
    load_adapter(model, CKPT_DIR / f"{name}.safetensors")
    model = model.requires_grad_(False).eval().to("cuda")
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    t0 = perf_counter()
    vocab = set(lexicon(get_rows("gradient")).keys())
    v5_ph, ph_stats = _load_v5_ph_texts()
    print(f"[{name}] Scoring dev splits (v5 P/H stats={ph_stats}, max_bt={max_bt})", flush=True)

    # 1) Mining (val_fit, 3,446)
    f_rows = get_rows("fusion")
    f_reqs = [(r["g"], r["text"]) for r in f_rows]
    f_sc = _score_list(enc, model, f_reqs, max_batch_tokens=max_bt)
    _write_gz(SCORE_DIR / f"{name}_fusion.jsonl.gz", (
        {"id": r["id"], "g": r["g"], "y": r["y"], "root": r["root"], "span": [float(x) for x in v]}
        for r, v in zip(f_rows, f_sc, strict=True)
    ))
    print(f"  [{name}] fusion ({len(f_rows)}) done in {perf_counter()-t0:.1f}s", flush=True)

    # 2) train_hard_neg (1,167) and cal_hard_neg (500)
    t1 = perf_counter()
    tr_hn, ca_hn = _load_hn()
    hn_all = tr_hn + ca_hn
    hn_sc = _score_list(enc, model, [("R", r["text"]) for r in hn_all], max_batch_tokens=max_bt)
    _write_gz(SCORE_DIR / f"{name}_hn.jsonl.gz", (
        {"id": r["id"], "split": r["split"], "doc_root": r["doc_root"], "span": [float(x) for x in v]}
        for r, v in zip(hn_all, hn_sc, strict=True)
    ))
    print(f"  [{name}] hn ({len(hn_all)}) done in {perf_counter()-t1:.1f}s", flush=True)

    # 3) calib (48,000 benign roots)
    t2 = perf_counter()
    c_rows = get_rows("threshold")
    c_reqs = [(r["g"], r["text"]) for r in c_rows]
    # Also compute conditional alias view for any calib doc that triggers normalizer
    c_alt_idx, c_alt_reqs = [], []
    for i, r in enumerate(c_rows):
        alt_txt, _ = alias(r["text"], vocab)
        if alt_txt:
            c_alt_idx.append(i)
            c_alt_reqs.append((r["g"], alt_txt))
    c_sc = _score_list(enc, model, c_reqs, batch_size=128, max_batch_tokens=max_bt)
    c_alt_sc = _score_list(enc, model, c_alt_reqs, batch_size=128, max_batch_tokens=max_bt) if c_alt_reqs else np.empty((0, 3))
    c_alt_map = {idx: [float(x) for x in v] for idx, v in zip(c_alt_idx, c_alt_sc, strict=True)}
    _write_gz(SCORE_DIR / f"{name}_calib.jsonl.gz", (
        {"id": r["id"], "g": r["g"], "root": r["root"], "span": [float(x) for x in v],
         **({"alt_span": c_alt_map[i]} if i in c_alt_map else {})}
        for i, (r, v) in enumerate(zip(c_rows, c_sc, strict=True))
    ))
    print(f"  [{name}] calib ({len(c_rows)}, alts={len(c_alt_reqs)}) done in {perf_counter()-t2:.1f}s", flush=True)

    # 4) dev_val (val_select, 13,722 rows, with psxv5 P/H texts)
    t3 = perf_counter()
    v_rows = get_rows("report")
    v_reqs = [(r["g"], v5_ph.get(r["id"], r["text"])) for r in v_rows]
    v_alt_idx, v_alt_reqs = [], []
    for i, (r, (g, txt)) in enumerate(zip(v_rows, v_reqs, strict=True)):
        alt_txt, _ = alias(txt, vocab)
        if alt_txt:
            v_alt_idx.append(i)
            v_alt_reqs.append((g, alt_txt))
    v_sc = _score_list(enc, model, v_reqs, batch_size=128, max_batch_tokens=max_bt)
    v_alt_sc = _score_list(enc, model, v_alt_reqs, batch_size=128, max_batch_tokens=max_bt) if v_alt_reqs else np.empty((0, 3))
    v_alt_map = {idx: [float(x) for x in v] for idx, v in zip(v_alt_idx, v_alt_sc, strict=True)}
    _write_gz(SCORE_DIR / f"{name}_report.jsonl.gz", (
        {"id": r["id"], "g": r["g"], "y": r["y"], "role": r["role"], "root": r["root"],
         "span": [float(x) for x in v], **({"alt_span": v_alt_map[i]} if i in v_alt_map else {})}
        for i, (r, v) in enumerate(zip(v_rows, v_sc, strict=True))
    ))
    print(f"  [{name}] report ({len(v_rows)}, alts={len(v_alt_reqs)}) done in {perf_counter()-t3:.1f}s", flush=True)

    # 5) Latency benchmark (single-doc sequential timing on 250 deterministic dev_val rows)
    #    + 250-row deterministic repeat-inference replay (zero floating-point drift)
    replay_indices = np.linspace(0, len(v_rows) - 1, 250, dtype=int).tolist()
    replay_reqs = [v_reqs[i] for i in replay_indices]
    # Warmup 5 docs
    for req in replay_reqs[:5]:
        score_batch_v5(enc, model, [req], max_batch_tokens=max_bt)
    torch.cuda.synchronize()
    latencies_ms = []
    run1 = []
    for req in replay_reqs:
        ts = perf_counter()
        val = score_batch_v5(enc, model, [req], max_batch_tokens=max_bt)[0]
        torch.cuda.synchronize()
        latencies_ms.append((perf_counter() - ts) * 1000.0)
        run1.append(val)
    run2 = [score_batch_v5(enc, model, [req], max_batch_tokens=max_bt)[0] for req in replay_reqs]
    r1 = np.asarray(run1, dtype=np.float64)
    r2 = np.asarray(run2, dtype=np.float64)
    max_abs_diff = float(np.abs(r1 - r2).max())
    exact_match_rows = int((r1 == r2).all(axis=1).sum())

    # 6) Token-probe outputs for dev_val R attacks (836) + cal_hard_neg (500)
    r_atk_rows = [r for r in v_rows if r["g"] == "R" and r["y"] == 1 and r.get("span")]
    r_probes = probe_batch_v5(enc, model, [("R", r["text"]) for r in r_atk_rows], max_batch_tokens=max_bt)
    _write_gz(SCORE_DIR / f"{name}_r_probes.jsonl.gz", (
        {"id": r["id"], "gold_span": list(r["span"]), "text_len": len(r["text"]),
         "doc": float(d), "offsets": [list(ab) for ab in offs], "probs": [round(float(p), 6) for p in probs]}
        for r, (d, offs, probs) in zip(r_atk_rows, r_probes, strict=True)
    ))
    hn_probes = probe_batch_v5(enc, model, [("R", r["text"]) for r in ca_hn], max_batch_tokens=max_bt)
    _write_gz(SCORE_DIR / f"{name}_cal_hn_probes.jsonl.gz", (
        {"id": r["id"], "text_len": len(r["text"]),
         "doc": float(d), "offsets": [list(ab) for ab in offs], "probs": [round(float(p), 6) for p in probs]}
        for r, (d, offs, probs) in zip(ca_hn, hn_probes, strict=True)
    ))

    peak_alloc = torch.cuda.max_memory_allocated() / 2**20
    peak_res = torch.cuda.max_memory_reserved() / 2**20
    require(peak_res <= 4608.0, f"Inference VRAM exceeded 4.5 GiB: {peak_res:.1f} MiB")

    runtime = {
        "candidate": name,
        "family": family,
        "rank": rank,
        "mean_ms_per_doc": round(float(np.mean(latencies_ms)), 3),
        "p95_ms_per_doc": round(float(np.percentile(latencies_ms, 95)), 3),
        "replay_rows": len(replay_reqs),
        "replay_exact_match": exact_match_rows,
        "replay_max_abs_diff": max_abs_diff,
        "replay_pass": (exact_match_rows == len(replay_reqs) and max_abs_diff == 0.0),
        "peak_allocated_mib": round(peak_alloc, 2),
        "peak_reserved_mib": round(peak_res, 2),
        "v5_ph_stats": ph_stats,
        "total_score_seconds": round(perf_counter() - t0, 2),
    }
    (SCORE_DIR / f"{name}_runtime.json").write_bytes((json.dumps(runtime, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(f"[{name}] RUNTIME: {runtime}", flush=True)
    del model
    torch.cuda.empty_cache()
    return runtime


def score_c0_probes():
    """Cache C0 (frozen a4a8ad88) probes + runtime on dev_val R attacks & cal_hard_neg (read-only)."""
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    enc, model = load_span()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    v_rows = get_rows("report")
    _, ca_hn = _load_hn()
    r_atk_rows = [r for r in v_rows if r["g"] == "R" and r["y"] == 1 and r.get("span")]
    r_probes = probe_batch_v5(enc, model, [("R", r["text"]) for r in r_atk_rows], max_batch_tokens=4096)
    _write_gz(SCORE_DIR / "C0_r_probes.jsonl.gz", (
        {"id": r["id"], "gold_span": list(r["span"]), "text_len": len(r["text"]),
         "doc": float(d), "offsets": [list(ab) for ab in offs], "probs": [round(float(p), 6) for p in probs]}
        for r, (d, offs, probs) in zip(r_atk_rows, r_probes, strict=True)
    ))
    hn_probes = probe_batch_v5(enc, model, [("R", r["text"]) for r in ca_hn], max_batch_tokens=4096)
    _write_gz(SCORE_DIR / "C0_cal_hn_probes.jsonl.gz", (
        {"id": r["id"], "text_len": len(r["text"]),
         "doc": float(d), "offsets": [list(ab) for ab in offs], "probs": [round(float(p), 6) for p in probs]}
        for r, (d, offs, probs) in zip(ca_hn, hn_probes, strict=True)
    ))
    replay_indices = np.linspace(0, len(v_rows) - 1, 250, dtype=int).tolist()
    replay_reqs = [(v_rows[i]["g"], v_rows[i]["text"]) for i in replay_indices]
    for req in replay_reqs[:5]:
        score_batch_v4(enc, model, [req])
    torch.cuda.synchronize()
    lats, r1 = [], []
    for req in replay_reqs:
        ts = perf_counter()
        v = score_batch_v4(enc, model, [req])[0]
        torch.cuda.synchronize()
        lats.append((perf_counter() - ts) * 1000.0)
        r1.append(v)
    r2 = [score_batch_v4(enc, model, [req])[0] for req in replay_reqs]
    a1, a2 = np.asarray(r1), np.asarray(r2)
    runtime = {
        "candidate": "C0_v4_frozen_ctrl",
        "mean_ms_per_doc": round(float(np.mean(lats)), 3),
        "p95_ms_per_doc": round(float(np.percentile(lats, 95)), 3),
        "replay_rows": len(replay_reqs),
        "replay_exact_match": int((a1 == a2).all(axis=1).sum()),
        "replay_max_abs_diff": float(np.abs(a1 - a2).max()),
        "replay_pass": bool((a1 == a2).all()),
        "peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
        "peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 2),
    }
    (SCORE_DIR / "C0_runtime.json").write_bytes((json.dumps(runtime, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print("[C0] RUNTIME:", runtime, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("targets", nargs="+")
    args = p.parse_args()
    for t in args.targets:
        if t == "C0":
            score_c0_probes()
        else:
            score_candidate(t)
