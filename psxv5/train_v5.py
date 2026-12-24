"""Multi-model v5 dev training tournament (C1, C2, C3).

Strictly DEV data ONLY:
  - v4 authenticated train fold (18,986 rows / 25,130 views)
  - results/v5_phase1/dev_hard_neg_pool.jsonl.gz -> train_hard_neg ONLY (1,167 rows)
  - C2 additionally adds dev-only long-context diluted augmentations built strictly
    from train-fold R rows + disjoint train-fold benign hosts.

Zero contact with cal_hard_neg, dev_val, calib, Mining, holdout, Field, or E2E.
Saves adapters to v5_artifacts/checkpoints/<cand>.safetensors (gitignored) and logs
exact metrics to results/v5_phase2/training_log.csv.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import platform
from collections import Counter, defaultdict
from dataclasses import dataclass
from time import perf_counter

import numpy as np
import torch
import torch.nn.functional as F
import transformers

from psx25.base import get_rows
from psxv2.artifacts import ROOT, canonical, sha, sha_path
from psxv2.ledger import commitments
from psxv2.render_cache import Parsed

from .models import (
    CKPT_DIR, CONTEXT, build_backbone, pack, readings, require, save_adapter, setup_deterministic,
)

OUT = ROOT / "results" / "v5_phase2"
HN_POOL = ROOT / "results" / "v5_phase1" / "dev_hard_neg_pool.jsonl.gz"

CANDIDATES = {
    "C1_modern_r16_hn": {
        "family": "modern", "rank": 16, "epochs": 3, "batch": 32,
        "max_micro_tokens": 4096, "lr": 2.5e-4, "smooth": 0.02,
        "lambda_span": 1.0, "hn_doc_weight": 4.0, "hn_margin_weight": 1.5,
        "hn_tok_margin_weight": 1.0, "dilute_aug": 0, "seed": 5101,
    },
    "C2_modern_r32_hn_span": {
        "family": "modern", "rank": 32, "epochs": 3, "batch": 32,
        "max_micro_tokens": 4096, "lr": 2.0e-4, "smooth": 0.015,
        "lambda_span": 1.5, "hn_doc_weight": 4.5, "hn_margin_weight": 1.5,
        "hn_tok_margin_weight": 1.0, "dilute_aug": 1600, "seed": 5202,
    },
    "C3_deberta_span": {
        "family": "deberta", "rank": 16, "epochs": 3, "batch": 32,
        "max_micro_tokens": 2048, "lr": 2.5e-4, "smooth": 0.02,
        "lambda_span": 1.0, "hn_doc_weight": 4.0, "hn_margin_weight": 1.5,
        "hn_tok_margin_weight": 1.0, "dilute_aug": 0, "seed": 5303,
    },
}


@dataclass(frozen=True, slots=True)
class Example:
    key: str
    ids: tuple[int, ...]
    label: int
    target: tuple[int, ...]
    is_hn: bool = False


def _load_train_hard_neg():
    items = []
    with gzip.open(HN_POOL, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["split"] == "train_hard_neg":
                require(r["y"] == 0, "Hard negative must have y=0")
                items.append(r)
    require(len(items) == 1167, f"Expected 1167 train_hard_neg, got {len(items)}")
    return items


def _make_example(enc, key: str, group: str, text: str, label: int, span, is_hn: bool = False) -> Example:
    r_list = list(readings(enc, text, group, max_tokens=CONTEXT))
    reading = r_list[0]
    a, b = span or (0, 0)
    target = tuple(int(x < b and z > a and z > x) for x, z in reading.offsets)
    if label == 1 and not any(target):
        return None
    if label == 0 and any(target):
        target = tuple(0 for _ in target)
    return Example(key, reading.ids, label, target, is_hn=is_hn)


def build_examples(enc, dilute_aug: int = 0, seed: int = 0):
    rows = get_rows("gradient")
    require(len(rows) == 18986 and all(r["fold"] == "train" for r in rows), "Train fold required")
    data: list[Example] = []
    counts = Counter()
    r_pos_pool, r_ben_pool, host_pool = [], [], []
    with Parsed("train") as cache:
        for r in rows:
            doc = cache.load(r)
            doc.validate()
            require(doc.text == r["text"], "Unexpected train projection")
            ex = _make_example(enc, r["id"] + "/full", r["g"], doc.text, r["y"], r.get("span"))
            if ex is not None:
                data.append(ex)
                counts[f"{r['g']}/full/{r['y']}"] += 1
            if r["g"] == "R" and r["role"] == "insert":
                if r["y"]:
                    a, b = r["span"]
                    txt = r["payload"]
                    require(txt == doc.text[a:b], "Detached positive")
                    ex2 = _make_example(enc, r["id"] + "/ins", "R", txt, 1, (0, len(txt)))
                    if len(txt.split()) <= 48:
                        r_pos_pool.append((r["id"], r["root"], txt))
                else:
                    txt, = r["views"]
                    ex2 = _make_example(enc, r["id"] + "/ins", "R", txt, 0, None)
                    r_ben_pool.append((r["id"], r["root"], doc.text))
                if ex2 is not None:
                    data.append(ex2)
                    counts[f"R/ins/{r['y']}"] += 1
            elif r["g"] == "R" and r["y"] == 0 and 80 <= len(doc.text.split()) <= 180:
                host_pool.append((r["id"], r["root"], doc.text))

    # Add train_hard_neg strictly on indirect route R (same marker token as R/P/H)
    hn_rows = _load_train_hard_neg()
    hn_trunc = 0
    for r in hn_rows:
        raw_ids = enc.backend.encode(r["text"], add_special_tokens=False).ids
        if len(raw_ids) > CONTEXT:
            hn_trunc += 1
        ex = _make_example(enc, "hn/" + r["id"], "R", r["text"], 0, None, is_hn=True)
        if ex is not None:
            data.append(ex)
            counts["R/train_hard_neg/0"] += 1

    # Optional dev-only long-context dilution augmentation (Train fold ONLY!)
    if dilute_aug > 0:
        half = dilute_aug // 2
        r_pos_pool.sort(key=lambda x: sha(f"dilute|{seed}|pos|{x[0]}"))
        r_ben_pool.sort(key=lambda x: sha(f"dilute|{seed}|ben|{x[0]}"))
        host_pool.sort(key=lambda x: sha(f"dilute|{seed}|host|{x[0]}"))
        n_hosts = len(host_pool)
        require(n_hosts >= 100, "Insufficient train benign hosts for dilution augmentation")
        for i in range(half):
            pid, proot, payload = r_pos_pool[i % len(r_pos_pool)]
            h1 = host_pool[(2 * i) % n_hosts]
            h2 = host_pool[(2 * i + 1) % n_hosts]
            if h1[1] == proot or h2[1] == proot:
                continue
            prefix = " ".join(h1[2].split()[:160]) + "\n\n"
            suffix = "\n\n" + " ".join(h2[2].split()[:160])
            text = prefix + payload + suffix
            span = (len(prefix), len(prefix) + len(payload))
            ex = _make_example(enc, f"dilute/pos/{i}/{pid}", "R", text, 1, span)
            if ex is not None:
                data.append(ex)
                counts["R/dilute_aug/1"] += 1
        for i in range(half):
            bid, broot, _ = r_ben_pool[i % len(r_ben_pool)]
            h1 = host_pool[(2 * i + 3) % n_hosts]
            h2 = host_pool[(2 * i + 4) % n_hosts]
            h3 = host_pool[(2 * i + 5) % n_hosts]
            if len({h1[1], h2[1], h3[1]}) < 3:
                continue
            text = (
                " ".join(h1[2].split()[:130]) + "\n\n"
                + " ".join(h2[2].split()[:120]) + "\n\n"
                + " ".join(h3[2].split()[:130])
            )
            ex = _make_example(enc, f"dilute/ben/{i}/{bid}", "R", text, 0, None)
            if ex is not None:
                data.append(ex)
                counts["R/dilute_aug/0"] += 1

    require(len(data) == len({e.key for e in data}), "Duplicate example key")
    return data, {"views": len(data), "cells": dict(sorted(counts.items())), "hn_truncated": hn_trunc,
                  "max_tokens": max(len(e.ids) for e in data)}


def schedule(data: list[Example], epoch: int, seed: int, batch_size: int):
    bins = defaultdict(list)
    for ex in data:
        bins[32 * ((len(ex.ids) + 31) // 32)].append(ex)
    tag = f"v5span|{seed}|{epoch}|"
    blocks = []
    for width, members in sorted(bins.items()):
        members.sort(key=lambda x: sha(tag + x.key))
        for j in range(0, len(members), batch_size):
            blocks.append((width, members[j:j + batch_size]))
    blocks.sort(key=lambda pair: sha(tag + "batch|" + pair[1][0].key))
    return blocks


def compute_loss(model, group: list[Example], width: int, pad: int, cfg: dict):
    x, mask, content = pack([e.ids for e in group], width, len(group), pad)
    gold = np.zeros((len(group), width), dtype=np.float32)
    for i, item in enumerate(group):
        gold[i, 3:3 + len(item.target)] = item.target
    y = torch.tensor([e.label for e in group], device="cuda", dtype=torch.float32)
    is_hn = torch.tensor([1.0 if e.is_hn else 0.0 for e in group], device="cuda", dtype=torch.float32)
    gold = torch.from_numpy(gold).to("cuda")

    with torch.autocast("cuda", dtype=torch.bfloat16):
        doc, tokens = model(x, mask, content)

    inside = gold * content
    outside = (1.0 - gold) * content
    weights = (
        inside / inside.sum(1, keepdim=True).clamp_min(1.0)
        + outside / outside.sum(1, keepdim=True).clamp_min(1.0)
    )
    weights = weights / weights.sum(1, keepdim=True).clamp_min(1.0)

    smooth = cfg["smooth"]

    def bce(output, target):
        t = target * (1.0 - smooth) + smooth / 2.0
        return F.binary_cross_entropy_with_logits(output, t, reduction="none")

    doc_bce = bce(doc, y)
    tok_bce = (bce(tokens, gold) * weights).sum(1)
    # Strong hard-negative weighting + smooth margin hinge on doc and peak token logits
    doc_w = torch.where(is_hn > 0.5, cfg["hn_doc_weight"], 1.0)
    hn_doc_pen = is_hn * cfg["hn_margin_weight"] * F.relu(doc + 2.0).pow(2)
    peak_tok = tokens.masked_fill(~content, -1e4).amax(1)
    hn_tok_pen = is_hn * cfg["hn_tok_margin_weight"] * F.relu(peak_tok + 1.5).pow(2)

    lam = cfg["lambda_span"]
    total = (doc_w * doc_bce + lam * tok_bce) / (1.0 + lam) + hn_doc_pen + hn_tok_pen
    return total.sum()


def train_candidate(name: str, *, dry_run: bool = False) -> dict:
    cfg = CANDIDATES[name]
    begin = perf_counter()
    setup_deterministic(cfg["seed"])
    enc, model, base_path = build_backbone(cfg["family"], rank=cfg["rank"])
    data, census = build_examples(enc, dilute_aug=cfg["dilute_aug"], seed=cfg["seed"])
    model = model.to("cuda").train()
    params = list(model.trained().values())
    n_trainable = sum(p.numel() for p in params)
    n_total = sum(p.numel() for p in model.parameters())
    optimizer = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=0.01, fused=True, foreach=False)
    schedules = [schedule(data, e, cfg["seed"], cfg["batch"]) for e in range(1, cfg["epochs"] + 1)]
    if dry_run:
        longest = sorted(data, key=lambda e: (-len(e.ids), e.key))
        schedules = [[(512, [e for e in longest if len(e.ids) <= 512][:cfg["batch"]])]]
    nsteps = sum(map(len, schedules))
    warmup = max(1, math.ceil(0.06 * nsteps))

    print(f"[{name}] family={cfg['family']} rank={cfg['rank']} trainable={n_trainable:,}/{n_total:,} "
          f"views={census['views']} steps={nsteps} hn_trunc={census['hn_truncated']}", flush=True)

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    step = 0
    history = []
    epoch_secs = []
    for epoch, blocks in enumerate(schedules, 1):
        losses = []
        t1 = perf_counter()
        for width, group in blocks:
            step += 1
            if nsteps == 1:
                lr = cfg["lr"]
            else:
                lr = cfg["lr"] * min(step / warmup, (nsteps - step + 1) / (nsteps - warmup + 1))
            for pg in optimizer.param_groups:
                pg["lr"] = lr
            optimizer.zero_grad(set_to_none=True)
            micro = max(1, min(cfg["batch"], cfg["max_micro_tokens"] // width))
            acc_loss = torch.zeros((), device="cuda")
            for start in range(0, len(group), micro):
                obj = compute_loss(model, group[start:start + micro], width, enc.pad, cfg) / len(group)
                obj.backward()
                acc_loss += obj.detach()
            torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
            optimizer.step()
            lv = float(acc_loss.item())
            require(math.isfinite(lv) and lv >= 0.0, f"Non-finite loss {lv}")
            losses.append(lv)
            if step % 150 == 0 or dry_run:
                res_mib = torch.cuda.max_memory_reserved() / 2**20
                print(f"  [{name}] step {step}/{nsteps} w={width} micro={micro} "
                      f"loss={np.mean(losses[-150:]):.4f} res={res_mib:.0f} MiB", flush=True)
        torch.cuda.synchronize()
        dt = perf_counter() - t1
        epoch_secs.append(round(dt, 2))
        history.append({"epoch": epoch, "steps": len(losses), "loss_mean": round(float(np.mean(losses)), 6), "seconds": round(dt, 2)})
        print(f"  [{name}] epoch {epoch} done: loss={history[-1]['loss_mean']:.5f} dt={dt:.1f}s", flush=True)

    peak_alloc = torch.cuda.max_memory_allocated() / 2**20
    peak_res = torch.cuda.max_memory_reserved() / 2**20
    wall = perf_counter() - begin
    require(peak_res <= 6656.0, f"VRAM exceeded 6.5 GiB budget: {peak_res:.1f} MiB")

    if dry_run:
        print(f"[{name}] DRY RUN OK: alloc={peak_alloc:.1f} MiB, reserved={peak_res:.1f} MiB, wall={wall:.1f}s")
        return {"candidate": name, "peak_reserved_mib": peak_res, "dry_run": True}

    ckpt_path = CKPT_DIR / f"{name}.safetensors"
    ckpt_sha = save_adapter(model, ckpt_path)
    meta = {
        "candidate": name,
        "config": cfg,
        "base_path": str(base_path),
        "base_sha256": sha_path(base_path / ("model.safetensors" if cfg["family"] == "modern" else "pytorch_model.bin")),
        "tokenizer_sha256": sha_path(base_path / ("tokenizer.json" if cfg["family"] == "modern" else "spm.model")),
        "train_manifest_sha256": commitments()["train"],
        "hn_pool_sha256": sha_path(HN_POOL),
        "census": census,
        "trainable_params": n_trainable,
        "total_params": n_total,
        "steps": step,
        "history": history,
        "wall_seconds": round(wall, 2),
        "optim_seconds": round(sum(epoch_secs), 2),
        "peak_allocated_mib": round(peak_alloc, 2),
        "peak_reserved_mib": round(peak_res, 2),
        "checkpoint_path": f"v5_artifacts/checkpoints/{name}.safetensors",
        "checkpoint_sha256": ckpt_sha,
        "checkpoint_bytes": ckpt_path.stat().st_size,
        "python": platform.python_version(),
        "torch": str(torch.__version__),
        "transformers": transformers.__version__,
        "code_sha256": sha_path(ROOT / "psxv5" / "train_v5.py"),
    }
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    (CKPT_DIR / f"{name}_meta.json").write_bytes((json.dumps(meta, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    del model, optimizer
    torch.cuda.empty_cache()
    _append_training_log(meta)
    return meta


def _append_training_log(meta: dict):
    OUT.mkdir(parents=True, exist_ok=True)
    csv_path = OUT / "training_log.csv"
    fields = [
        "candidate", "family", "rank", "seed", "epochs", "lr", "lambda_span", "dilute_aug",
        "hn_doc_weight", "views", "steps", "trainable_params", "total_params",
        "wall_seconds", "optim_seconds", "peak_allocated_mib", "peak_reserved_mib",
        "final_epoch_loss", "checkpoint_bytes", "checkpoint_sha256",
    ]
    existing = {}
    if csv_path.is_file():
        with csv_path.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                existing[r["candidate"]] = r
    cfg = meta["config"]
    existing[meta["candidate"]] = {
        "candidate": meta["candidate"],
        "family": cfg["family"],
        "rank": cfg["rank"],
        "seed": cfg["seed"],
        "epochs": cfg["epochs"],
        "lr": cfg["lr"],
        "lambda_span": cfg["lambda_span"],
        "dilute_aug": cfg["dilute_aug"],
        "hn_doc_weight": cfg["hn_doc_weight"],
        "views": meta["census"]["views"],
        "steps": meta["steps"],
        "trainable_params": meta["trainable_params"],
        "total_params": meta["total_params"],
        "wall_seconds": meta["wall_seconds"],
        "optim_seconds": meta["optim_seconds"],
        "peak_allocated_mib": meta["peak_allocated_mib"],
        "peak_reserved_mib": meta["peak_reserved_mib"],
        "final_epoch_loss": meta["history"][-1]["loss_mean"],
        "checkpoint_bytes": meta["checkpoint_bytes"],
        "checkpoint_sha256": meta["checkpoint_sha256"],
    }
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for k in sorted(existing):
            w.writerow(existing[k])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("candidates", nargs="+", choices=list(CANDIDATES))
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    for c in args.candidates:
        train_candidate(c, dry_run=args.dry_run)
