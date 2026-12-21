"""Train/replay the low-rank span detector, strictly on authenticated Train inputs."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from time import perf_counter
import math
import platform

import numpy as np
from safetensors.torch import save
import torch
import torch.nn.functional as F
import transformers

from psx25.base import get_rows
from psxv2.artifacts import canonical, model_root, sha, sha_path
from psxv2.backbone import tokenizer
from psxv2.ledger import commitments
from psxv2.render_cache import Parsed
from psxv2.windows import Encoder

from .span import (CODE, DEV, REG, RANK, SEED, WEIGHTS, SpanNet, immutable, pack, readings,
                   record, require, setup)

EPOCHS = 3
BATCH = 32
MAX_PAD_TOKENS = 4096
LR = 0.00025
SMOOTHING = 0.02


@dataclass(frozen=True, slots=True)
class Example:
    key: str
    ids: tuple[int, ...]
    label: int
    target: tuple[int, ...]


def examples(enc):
    rows = get_rows("gradient")
    require(len(rows) == 18986 and all(r["fold"] == "train" for r in rows), "Train required")
    data, groups, signatures = [], Counter(), sha256()

    def add(row, kind, text, span):
        key = row["id"] + "/" + kind
        label = row["y"]
        reading, = readings(enc, text, row["g"])
        a, b = span or (0, 0)
        target = tuple(int(x < b and z > a) for x, z in reading.offsets)
        require(int(any(target)) == label and len(target) == len(reading.ids) - 4,
                "Unmatched target")
        signatures.update(canonical([key, row["row_sha256"], reading.ids, label, target]) + b"\n")
        data.append(Example(key, reading.ids, label, target))
        groups[f"{row['g']}/{kind}/{label}"] += 1

    with Parsed("train") as cache:
        for r in rows:
            doc = cache.load(r)
            doc.validate()
            require(doc.text == r["text"], "Unexpected training projection")
            add(r, "full", doc.text, r.get("span"))
            if r["g"] == "R" and r["role"] == "insert":
                if r["y"]:
                    a, b = r["span"]
                    txt = r["payload"]
                    require(txt == doc.text[a:b], "Detached positive")
                else:
                    txt, = r["views"]
                    require(txt in doc.text and not r.get("payload"), "Detached control")
                add(r, "registered_insert", txt, (0, len(txt)) if r["y"] else None)

    require(len(data) == len({v.key for v in data}) == 25130, "Duplicate/missing training views")
    return data, {"rows": len(rows), "roots": len({r["root"] for r in rows}),
                  "views": len(data), "cells": dict(groups), "training_sha256": signatures.hexdigest(),
                  "max_tokens": max(len(x.ids) for x in data),
                  "content_tokens": sum(len(x.target) for x in data)}


def schedule(data, epoch):
    bins = defaultdict(list)
    for ex in data:
        bins[32 * ((len(ex.ids) + 31) // 32)].append(ex)
    seed = f"span|{SEED}|{epoch}|"
    blocks = []
    for width, members in sorted(bins.items()):
        members.sort(key=lambda x: sha(seed + x.key))
        for j in range(0, len(members), BATCH):
            batch = members[j:j+BATCH]
            blocks.append((width, batch))
    blocks.sort(key=lambda pair: sha(seed + "batch|" + pair[1][0].key))
    return blocks


def loss(learner, group, width, pad):
    x, mask, content = pack([e.ids for e in group], width, len(group), pad)
    gold = np.zeros((len(group), width), dtype=np.float32)
    for i, item in enumerate(group):
        gold[i, 3:3+len(item.target)] = item.target
    y = torch.tensor([e.label for e in group], device="cuda", dtype=torch.float32)
    gold = torch.from_numpy(gold).to("cuda")
    with torch.autocast("cuda", dtype=torch.bfloat16):
        doc, tokens = learner(x, mask, content)
    # Balance background and payload tokens within each example. Prefix and pad are excluded.
    inside = gold * content
    outside = (1. - gold) * content
    weights = (inside / inside.sum(1, keepdim=True).clamp_min(1.) +
               outside / outside.sum(1, keepdim=True).clamp_min(1.))
    weights = weights / weights.sum(1, keepdim=True)
    def bce(output, target):
        target = target * (1. - SMOOTHING) + SMOOTHING / 2
        return F.binary_cross_entropy_with_logits(output, target, reduction="none")
    token_loss = (bce(tokens, gold) * weights).sum(1)
    return torch.stack((bce(doc, y), token_loss)).mean(0).sum()


def state(model):
    return save({k: p.detach().cpu().contiguous() for k, p in sorted(model.trained().items())})


def train(*, pilot=False, replay=False):
    begin = perf_counter()
    if replay:
        require(WEIGHTS.is_file() and (DEV/"round3_fit.json").is_file(), "No training evidence")
    device = setup()
    path = model_root("modern")
    enc = Encoder(tokenizer(path))
    data, census = examples(enc)
    model = SpanNet(path).to("cuda").train()
    params = list(model.trained().values())
    optimizer = torch.optim.AdamW(params, lr=LR, weight_decay=.01, fused=True, foreach=False)
    schedules = [schedule(data, e) for e in range(1, EPOCHS+1)]
    nsteps = sum(map(len, schedules))
    warmup = math.ceil(.06 * nsteps)
    config = {"protocol": sha_path(REG), "seed":SEED, "rank":RANK, "base_sha256":
              sha_path(path/"model.safetensors"), "manifest":commitments()["train"],
              "tokenizer_sha256":sha_path(path/"tokenizer.json"), "epochs":EPOCHS,
              "updates":nsteps, "lr":LR, "smooth":SMOOTHING, "batch":BATCH,
              "max_micro_tokens":MAX_PAD_TOKENS, "warmup":warmup, "training":census,
              "code":{n:sha_path(CODE/n) for n in ("span.py","fit_span.py")},
              "parameters":sum(p.numel() for p in params),
              "total_parameters":sum(p.numel() for p in model.parameters()),
              "python":platform.python_version(), "transformers":transformers.__version__,
              "device":device, "optimizer":"AdamW fused", "precision":"bf16 autocast",
              "schedule_sha256":sha(canonical([[[w,[e.key for e in group]] for w,group in batches]
                                              for batches in schedules]))}
    if pilot:
        # Test full-size, worst-case shapes with real Train examples.
        long = sorted(data, key=lambda e: (-len(e.ids), e.key))
        schedules = [[(w, [item for item in long if len(item.ids) <= w][:BATCH])
                      for w in (512, 384, 256, 192, 128, 64)]]
    else:
        record("round3_lock.json", config)
    print("Training" if not pilot else "Pilot", census, "parameters",config["parameters"],
          "scheduled steps", nsteps, flush=True)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    t0 = perf_counter()
    step, trace, summaries, timing = 0, [], [], []
    for epoch, blocks in enumerate(schedules, 1):
        local, t1 = [], perf_counter()
        for width, group in blocks:
            step += 1
            lr = LR * min(step/warmup, (nsteps-step+1)/(nsteps-warmup+1))
            for param in optimizer.param_groups:
                param["lr"] = lr
            optimizer.zero_grad(set_to_none=True)
            value = torch.zeros((), device="cuda")
            micro = min(BATCH, MAX_PAD_TOKENS//width)
            for start in range(0, len(group), micro):
                objective = loss(model, group[start:start+micro], width, enc.pad) / len(group)
                objective.backward()
                value += objective.detach()
            norm = torch.nn.utils.clip_grad_norm_(params, 1., error_if_nonfinite=True)
            optimizer.step()
            scalar = value.item()
            require(math.isfinite(scalar) and scalar >= 0, "Bad loss")
            trace.append([step, width, len(group), lr.hex(), scalar.hex(), norm.item().hex()])
            local.append(scalar)
            if pilot or step % 75 == 0:
                print("step", step, "width", width, "micro", micro, "loss",
                      round(float(np.mean(local[-75:])), 6), "seconds", round(perf_counter()-t0, 1),
                      "reserved MiB", torch.cuda.max_memory_reserved()/2**20, flush=True)
        torch.cuda.synchronize()
        timing.append(perf_counter()-t1)
        summaries.append({"epoch":epoch, "loss_mean":float(np.mean(local)), "steps":len(local),
                          "adapter_sha256":sha(state(model))})
        print("epoch", summaries[-1], "seconds", timing[-1], flush=True)
    stats = {"wall_seconds":perf_counter()-begin, "optim_seconds":sum(timing),
             "epoch_seconds":timing, "peak_allocated_MiB":torch.cuda.max_memory_allocated()/2**20,
             "peak_reserved_MiB":torch.cuda.max_memory_reserved()/2**20, "device":device}
    if pilot:
        if not (DEV/"round3_pilot.json").exists():
            record("round3_pilot.json", {**stats, "config":config, "trace":trace,
                                         "pilot":summaries, "retained_weights":False})
        print("Pilot complete", stats, flush=True)
        return
    require(nsteps == step and all(p.grad is not None for p in params), "Skipped steps or tensors")
    data_sha = immutable(WEIGHTS, state(model))
    trace_sha = record("round3_steps.json", trace)
    digest = record("round3_fit.json", {**config, "history":summaries, "weights_sha256":data_sha,
                                       "gradient_trace":trace_sha})
    print("Fit",digest,stats, flush=True)
    fname = "round3_retrain.json" if replay else "round3_runtime.json"
    if not (DEV/fname).exists():
        record(fname, {**stats, "run":"replay" if replay else "fit", "fit_sha256":digest,
                       "recomputed_checkpoint":data_sha, "recomputed_trace":trace_sha})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--replay", action="store_true")
    train(**vars(parser.parse_args()))
