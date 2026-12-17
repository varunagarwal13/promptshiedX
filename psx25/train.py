"""One fresh train-only run. --repeat replays gradients and hashes without replacing evidence."""
from __future__ import annotations

import argparse
import hashlib
import math
import time
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import torch
import torch.nn.functional as F

from psxv2.artifacts import canonical, manifest, model_root, sha_path, verify
from psxv2.backbone import cuda_observation, optimizer, routed_logits, seed_model, tokenizer
from psxv2.inference import Predict, configure, pack
from psxv2.ledger import write_lines
from psxv2.pilot import peak_rss
from psxv2.protocol import hardware_passed
from psxv2.windows import Encoder

from .base import OUT, STORE, check, config, get_rows, lock_prerequisites, modules, save, signed
from .sampling import batch_order, pool, records, select_views

TRACE = STORE / "train"
FIT = OUT / "training.json"
LOCK = OUT / "training_lock.json"


def objective(z, cfg):
    """D+, D-, I+, I- in this order. Pair strictly within a signed route."""
    if z.shape != (4, 2):
        raise ValueError("Wrong microbatch")
    gap = z[:, 1] - z[:, 0]
    pos, neg = gap[::2], gap[1::2]
    # Binary targets equivalent to two-class label smoothing.
    high = 1 - cfg["smoothing"] / 2
    smooth = (F.softplus(-pos) + (1-high) * pos + F.softplus(neg) - (1-high) * neg).mean() / 2
    focus = (torch.sigmoid(neg).square() * F.softplus(neg)).mean()
    pair = F.softplus(cfg["margin"] + neg - pos).mean()
    return smooth + cfg["negative_focal"] * focus + cfg["pairwise"] * pair


def lr_at(k, cfg):
    n = cfg["updates_per_epoch"] * cfg["epochs"]
    warmup = cfg["warmup"]
    return cfg["learning_rate"] * min(k/warmup, (n-k+1)/(n-warmup+1))


def census(order):
    return {"cells": dict(Counter(x.cell for x in order)),
            "channel": dict(Counter(x.ex.group + str(x.ex.y) for x in order)),
            "repeats": dict(Counter(x.cell + "_" + x.repeat for x in order)),
            "families": dict(Counter(x.ex.family + "_" + x.kind for x in order)),
            "rows": len(set(v.ex.row for v in order)), "roots": len(set(v.ex.root for v in order))}


def score_negative_slots(model, enc, data):
    before = time.perf_counter()
    negatives = [v for v in data if not v.ex.y]
    predict = Predict(model, enc.pad)
    values = {}
    for start in range(0, len(negatives), 256):
        block = negatives[start:start + 256]
        h = predict([(v.ex.indirect, v.ex.ids) for v in block])
        for v, z in zip(block, h, strict=True):
            check(math.isfinite(z) and v.key not in values, "Nonfinite/duplicate negative")
            values[v.key] = float(z)
    return values, time.perf_counter() - before


def training_epoch(model, opt, enc, ordered, cfg, epoch):
    batch = cfg["micro"] * cfg["accum"]
    model.train()
    steps = []
    start = time.perf_counter()
    for start_idx in range(0, len(ordered), batch):
        group = ordered[start_idx:start_idx + batch]
        check([v.cell for v in group] == ["D1", "D0", "I1", "I0"] * cfg["accum"], "Pair mismatch")
        k = (epoch-1)*cfg["updates_per_epoch"] + start_idx//batch + 1
        lr = lr_at(k, cfg)
        for p in opt.param_groups:
            p["lr"] = lr
        x, mask, routes = pack([(v.ex.indirect, v.ex.ids) for v in group], 256, enc.pad)
        opt.zero_grad(set_to_none=True)
        loss_sum = torch.zeros((), dtype=torch.float32, device="cuda")
        for j in range(0, batch, cfg["micro"]):
            sl = slice(j, j+cfg["micro"])
            with torch.autocast("cuda", dtype=torch.bfloat16):
                z = routed_logits(model, x[sl], mask[sl], routes[sl])
            loss = objective(z.float(), cfg) / cfg["accum"]
            loss.backward()
            loss_sum += loss.detach()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), cfg["clip"], error_if_nonfinite=True)
        opt.step()
        value = loss_sum.item()
        check(math.isfinite(value) and value >= 0, "Nonfinite training loss")
        steps.append({"step": k, "lr": lr.hex(), "loss": value.hex(), "norm": norm.item().hex()})
        if k % 80 == 0:
            print("update", k, "loss", round(math.fsum(float.fromhex(i["loss"]) for i in steps[-80:])/80, 6),
                  "seq/s", round(len(steps)*batch/(time.perf_counter()-start), 2),
                  "peak MiB", torch.cuda.max_memory_reserved()/2**20, flush=True)
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    return steps, {"epoch": epoch, "seconds": elapsed, "seq_per_s": len(ordered)/elapsed,
                   "updates": len(steps), "examples": len(ordered), **census(ordered),
                   "loss": math.fsum(float.fromhex(r["loss"]) for r in steps)/len(steps)}


def digest_lines(items):
    h = hashlib.sha256()
    count = 0
    for row in items:
        h.update(canonical(row) + b"\n")
        count += 1
    return {"sha256": h.hexdigest(), "count": count}


def identity():
    return {**lock_prerequisites(), "code": modules("base", "train", "sampling"),
            "pilot": hardware_passed("modern")["receipt_sha256"]}


def checkpoint(epoch):
    if epoch not in (1, 2, 3):
        raise ValueError("Invalid epoch")
    return STORE / "weights" / f"epoch{epoch}"


def check_fit():
    history = signed(FIT)
    origin = signed(LOCK)
    check(origin["source"] == identity() and history["lock"] == sha_path(LOCK)
          and history["finished"] and history["selected_epoch"] == 3, "Fit mismatch")
    verify(checkpoint(3), history["weights"]["3"])
    return history


def run(repeat=False):
    started = time.perf_counter()
    cfg = config()["fit"]
    configure(cfg["seed"])
    pilot = hardware_passed("modern")
    env = cuda_observation()
    check(env["device"] == pilot["device"]["device"] and env["torch"] == pilot["device"]["torch"]
          and env["bf16_supported"] and pilot["precision"] == "bf16" and cfg["encoder"] == "modern"
          and cfg["epochs"] == 3 and cfg["accum"] * cfg["micro"] == pilot["effective_batch"],
          "Hardware or config drift")
    if repeat:
        previous = check_fit()
        check(not (OUT / "training_repeat.json").exists(), "Repeat exists")
    else:
        check(not FIT.exists() and not (OUT / "freeze.json").exists(), "No second fit")
    data = get_rows("gradient")
    enc = Encoder(tokenizer(model_root("modern")))
    prepared = pool(data, enc)
    first = batch_order(select_views(prepared, 1, cfg), 1, cfg, {})
    lock = {"source": identity(), "fit": cfg, "device": env, "census": prepared[2],
            "first_order": digest_lines(records(first, 1, cfg)),
            "sequence_budget": cfg["updates_per_epoch"]*cfg["epochs"]*cfg["accum"]*cfg["micro"]}
    pre = OUT / "training_lock.prestep.json"
    if pre.exists():
        before_fix = signed(pre)
        check(before_fix["first_order"] == lock["first_order"] and before_fix["fit"] == cfg,
              "Schedule changed after pre-step shape correction")
        lock["pre_step_sha256"] = sha_path(pre)
    if LOCK.exists():
        check(signed(LOCK) == lock, "Training identity changed")
    else:
        save(LOCK, lock)
    print("training lock", sha_path(LOCK), "sequences", lock["sequence_budget"], flush=True)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    model = seed_model("modern", pilot["gradient_checkpointing"])
    check(sum(p.numel() for p in model.parameters()) == pilot["parameters"], "Wrong backbone")
    opt = optimizer(model, cfg["learning_rate"])
    logs, weights, epochs = {}, {}, []

    def log(name, items):
        path = TRACE / name
        if repeat or path.exists():
            item = digest_lines(items)
            check(sha_path(path) == item["sha256"], "Changed trace " + name)
        else:
            item = write_lines(path, items)
        if repeat:
            check(item == previous["logs"][name], "Replay mismatch " + name)
        logs[name] = item

    for epoch in range(1, 4):
        views = select_views(prepared, epoch, cfg)
        hardness, mining_s = {}, 0.
        if epoch > 1:
            hardness, mining_s = score_negative_slots(model, enc, views)
            log(f"hardness{epoch}.jsonl", ({"train_view": k, "margin": h.hex(), "fold": "train"}
                                         for k, h in hardness.items()))
        ordered = batch_order(views, epoch, cfg, hardness)
        log(f"exposures{epoch}.jsonl", records(ordered, epoch, cfg))
        steps, report = training_epoch(model, opt, enc, ordered, cfg, epoch)
        report["mining_seconds"] = mining_s
        epochs.append(report)
        log(f"steps{epoch}.jsonl", steps)
        model.eval()
        path = checkpoint(epoch)
        if repeat or path.exists():
            with TemporaryDirectory(dir=STORE) as temp:
                model.save_pretrained(temp, safe_serialization=True)
                info = manifest(Path(temp))
                verify(path, info)
        else:
            model.save_pretrained(path, safe_serialization=True)
            info = manifest(path)
        check("model.safetensors" in info, "Weight file absent")
        if repeat:
            check(info == previous["weights"][str(epoch)], "Replayed weights changed")
        weights[str(epoch)] = info
        print("epoch", report, "weights", info["model.safetensors"], flush=True)
    check(signed(LOCK) == lock and lock["source"] == identity(), "Training inputs changed")
    total = sum(v["examples"] for v in epochs)
    check(total == lock["sequence_budget"], "Short training run")
    rec = {"lock": sha_path(LOCK), "weights": weights, "logs": logs, "epochs": epochs,
           "selected_epoch": 3, "finished": True, "seconds": time.perf_counter()-started,
           "reserved_MiB": torch.cuda.max_memory_reserved()/2**20, "peak_process_GiB": peak_rss()/2**30,
           "training_role": "train", "skipped": 0, "release": False}
    if repeat:
        rec.update({"prior": sha_path(FIT), "all_epochs_and_traces_identical": True})
    print("fit complete", save(OUT / "training_repeat.json" if repeat else FIT, rec))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", action="store_true")
    run(ap.parse_args().repeat)
