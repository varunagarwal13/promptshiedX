"""One isolated engineering run. Refuse a reused output directory or a broken split lock."""
from __future__ import annotations

import argparse
import gc
import math
import time
from collections import Counter

import numpy as np
import torch

from .artifacts import (
    CONFIGS,
    REPORTS,
    canonical,
    manifest,
    model_root,
    read,
    sha,
    sha_path,
    verify,
    write,
)
from .backbone import cuda_observation, optimizer, routed_logits, seed_model, tokenizer
from .inference import Predict, checkpoint_dir, configure, pack
from .ledger import code_identity, commitments, load_fold, write_lines
from .mining import select
from .native import ingest
from .pilot import peak_rss
from .protocol import (
    config,
    hardware_passed,
    preregistration,
    sign_local,
    verify_local,
)
from .render_cache import Parsed, paths
from .schedule import exposures, order, prepare
from .scoring import Engine
from .windows import Encoder

TRAIN_CODE = ("artifacts", "backbone", "inference", "ir", "ledger", "mining", "native",
              "protocol", "render_cache", "schedule", "scoring", "training", "windows")
REPLAY_PER_GROUP = 256


def require_allocation():
    lock = verify_local(read(REPORTS / "allocation.json"))
    audit = verify_local(read(REPORTS / "audit.json"))
    replay = verify_local(read(REPORTS / "replay.json"))
    if (lock["receipts"] != commitments() or audit["manifests"] != lock["receipts"]
            or lock["builder"] != code_identity(lock["builder"])
            or lock["prior"] != sha_path(REPORTS / "universe.json")
            or replay["prior"] != sha_path(REPORTS / "allocation.json")
            or len(audit["intersections"]) != 6
            or replay["receipts"] != lock["receipts"] or not replay["all_commitments_equal"]
            or audit["status"] != "PASS_DEVELOPMENT_ONLY" or audit["release"]
            or audit["confirmed_zero_leakage_all_splits"]
            or any(audit["pooled_cross_fold_hits"].values())
            or any(any(p.values()) for p in audit["intersections"].values())):
        raise RuntimeError("Failed audit")
    return lock


def control_run(alias):
    if (REPORTS / "selection.json").exists():
        raise PermissionError("Selection is already frozen")
    passing = []
    for name in read(CONFIGS / "pilot.json")["backbone_priority"]:
        try:
            hardware_passed(name)
            passing.append(name)
        except RuntimeError:
            pass
    if not passing or alias not in passing[:2]:
        raise PermissionError("Unregistered or ineligible backbone")
    if alias != passing[0]:
        previous = verify_local(read(REPORTS / "runs" / passing[0] / "ranking.json"))
        if (previous["pass"] or previous["manifests"] != commitments()
                or previous["attempt"] != 1 or previous["alias"] != passing[0]):
            raise PermissionError("No retry is authorized")
    return passing.index(alias) + 1


def train_epoch(model, opt, scaler, dtype, enc, ordered, start_step, total, fit, pilot):
    batch = pilot["effective_batch"]
    micro = pilot["microbatch"]
    accum = pilot["accumulation"]
    losses, norms, steps = [], [], []
    warmup = min(fit["warmup_limit"], total - 1)
    begin = time.perf_counter()
    model.train()
    for pos in range(0, len(ordered), batch):
        k = start_step + pos // batch
        cases = ordered[pos:pos + batch]
        lr = fit["base_lr"] * min(k / warmup, (total - k + 1) / (total - warmup + 1))
        for group in opt.param_groups:
            group["lr"] = lr
        x, mask, routes = pack([(e.indirect, e.ids) for e in cases], 256, enc.pad)
        y = torch.tensor([e.y for e in cases], dtype=torch.long, device="cuda")
        opt.zero_grad(set_to_none=True)
        amount = torch.zeros((), device="cuda", dtype=torch.float32)
        for j in range(0, batch, micro):
            sl = slice(j, j + micro)
            with torch.autocast("cuda", dtype=dtype):
                z = routed_logits(model, x[sl], mask[sl], routes[sl])
                loss = torch.nn.functional.cross_entropy(z, y[sl]) / accum
            scaler.scale(loss).backward()
            amount += loss.detach()
        scaler.unscale_(opt)
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), fit["clip"], error_if_nonfinite=True)
        previous = scaler.get_scale()
        scaler.step(opt)
        scaler.update()
        value = amount.item()
        if not math.isfinite(value) or scaler.get_scale() < previous:
            raise FloatingPointError("Invalid optimizer step")
        losses.append(value)
        norms.append(norm.item())
        steps.append({"step": k, "lr_hex": float(lr).hex(), "loss_hex": value.hex(),
                      "norm_hex": norms[-1].hex(), "scale": scaler.get_scale()})
        if k % 32 == 0 or pos + batch == len(ordered):
            elapsed = time.perf_counter() - begin
            print("update", k, "/", total, "avg_loss", round(np.mean(losses[-32:]), 6),
                  "seq/s", round((pos + batch) / elapsed, 2), "reserved_MiB",
                  torch.cuda.max_memory_reserved()/2**20, flush=True)
    torch.cuda.synchronize()
    seconds = time.perf_counter() - begin
    return steps, {"seconds": seconds, "examples": len(ordered), "updates": len(steps),
                   "seq_per_s": len(ordered) / seconds, "mean_loss": float(np.mean(losses)),
                   "min_loss": min(losses), "max_loss": max(losses), "max_gradient_norm": max(norms),
                   "effective_replays": sum(e.replay for e in ordered),
                   "by_route": dict(Counter(f"{e.group}_{e.y}" for e in ordered))}


def find_replays(model, enc, train, second_schedule):
    # Query the mining partition once, between epochs. Raw documents never
    # enter optimizer state or the training collator.
    controls = [r for r in load_fold("val_fit", purpose="mine")
                if r["g"] in {"D", "R"} and not r["y"]]
    admissible = {e.row for e in second_schedule if not e.y}
    candidates = [r for r in train if r["id"] in admissible and r["g"] in {"D", "R"}]
    engine = Engine(enc, Predict(model, enc.pad))
    values = []
    before = time.perf_counter()
    for j in range(0, len(controls), 64):
        docs = [ingest(row) for row in controls[j:j+64]]
        values.extend(s[0].scores()["normalized"] for s in engine.views(docs))
    ids, diagnostics = select(candidates, controls, values, per_group=REPLAY_PER_GROUP)
    if len(ids) != 2 * REPLAY_PER_GROUP:
        raise ValueError("Hard negative supply did not meet the scheduled count")
    records = [{"fold": "val_fit", "id": r["id"], "score_hex": float(value).hex(), "g": r["g"]}
               for r, value in zip(controls, values, strict=True)]
    return ids, records, {"rounds": 1, "source": "val_fit", "destination": "train",
                          "seconds": time.perf_counter() - before, "groups": diagnostics,
                          "inference": engine.batches.stats()}


def train(alias):
    wall = time.perf_counter()
    cfg = config()
    pilot = hardware_passed(alias)
    attempt = control_run(alias)
    require_allocation()
    configure(cfg["seed"])
    device = cuda_observation()
    if device["device"] != pilot["device"]["device"] or device["torch"] != pilot["device"]["torch"]:
        raise ValueError("Pilot and run hardware differ")
    out = checkpoint_dir(alias).parent
    records = REPORTS / "runs" / alias
    if (records / "training.json").exists() or checkpoint_dir(alias).exists():
        raise PermissionError("Never overwrite a fitting result")
    out.mkdir(parents=True, exist_ok=True)
    records.mkdir(parents=True, exist_ok=True)
    train_rows = load_fold("train", purpose="fit")
    enc = Encoder(tokenizer(model_root(alias)))
    with Parsed("train") as cache:
        schedule, skipped, census = prepare(train_rows, cache, enc)
    batch = pilot["effective_batch"]
    total = len(schedule[1]) // batch + (len(schedule[2]) + 2 * REPLAY_PER_GROUP) // batch
    if (not total or cfg["fit"]["epochs"] != 2 or cfg["fit"]["mining_rounds"] != 1
            or batch != 32 or cfg["seed"] != 17 or pilot["length"] != 256):
        raise ValueError("Unregistered training parameters")
    budget = verify_local(read(REPORTS / "fit_budget.json"))
    projected = budget["plans"][alias]
    check_order, _ = order(schedule[1], cfg["seed"], 1)
    if (budget["manifests"] != commitments() or projected["expected_optimizer_steps"] != total
            or projected["eligible_views"] != census or projected["pilot"] != pilot["receipt_sha256"]
            or projected["epoch1_exposure_sha256"] != sha(canonical([e.record() for e in check_order]))):
        raise RuntimeError("Preflight tensor order mismatch")
    lock = {"alias": alias, "attempt": attempt, "pilot": pilot["receipt_sha256"],
            "preflight_sha256": sha_path(REPORTS / "fit_budget.json"),
            "algorithm": "dual_origin_binary", "seed": cfg["seed"], "updates": total,
            "fit": cfg["fit"], "registered": preregistration(), "manifests": commitments(),
            "audit_sha256": sha_path(REPORTS / "audit.json"),
            "replay_sha256": sha_path(REPORTS / "replay.json"),
            "native_sha256": sha_path(paths("train")[2]),
            "environment_sha256": sha_path(REPORTS / "environment.json"),
            "schedule": census, "skipped_no_full_window": len(skipped),
            "code": code_identity(TRAIN_CODE), "device": device,
            "planned_seconds_including_25pct": total * batch * 1.25 / min(pilot["block_rates"])}
    lock_path = records / "training_lock.json"
    if lock_path.exists():
        if verify_local(read(lock_path)) != lock:
            raise PermissionError("Training lock changed")
        lock_hash = sha_path(lock_path)
    else:
        lock_hash = write(lock_path, sign_local(lock))
    print("fit lock", lock_hash, alias, attempt, census, "updates", total, flush=True)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    model = seed_model(alias, pilot["gradient_checkpointing"])
    if sum(p.numel() for p in model.parameters()) != pilot["parameters"]:
        raise ValueError("Pilot parameter count changed")
    dtype = torch.bfloat16 if pilot["precision"] == "bf16" else torch.float16
    opt = optimizer(model, cfg["fit"]["base_lr"])
    scaler = torch.amp.GradScaler("cuda", enabled=dtype == torch.float16, init_scale=256)
    logs, epoch_info = {}, []
    k = 1
    replays = ()
    for epoch in (1, 2):
        ordered, tail = order(schedule[epoch], cfg["seed"], epoch, replays, batch)
        skipped.extend(tail)
        name = f"exposures_{epoch}.jsonl"
        logs[name] = write_lines(out / name, exposures(ordered, epoch, k, batch))
        updates, report = train_epoch(model, opt, scaler, dtype, enc, ordered, k, total, cfg["fit"], pilot)
        k += len(updates)
        epoch_info.append(report)
        name = f"steps_{epoch}.jsonl"
        logs[name] = write_lines(out / name, updates)
        print("epoch", epoch, report, flush=True)
        if epoch == 1:
            replays, queries, mining = find_replays(model, enc, train_rows, schedule[2])
            logs["mining.jsonl"] = write_lines(out / "mining.jsonl", queries)
            logs["replays.jsonl"] = write_lines(out / "replays.jsonl", ({"id": i} for i in replays))
            print("mined", mining, flush=True)
    if k - 1 != total:
        raise RuntimeError("Incorrect batch cardinality")
    logs["skipped.jsonl"] = write_lines(out / "skipped.jsonl", skipped)
    del opt
    gc.collect()
    model.eval()
    model.save_pretrained(checkpoint_dir(alias), safe_serialization=True)
    params = manifest(checkpoint_dir(alias))
    if "model.safetensors" not in params or "config.json" not in params:
        raise RuntimeError("Checkpoint incomplete")
    verify(checkpoint_dir(alias), params)
    if (lock["manifests"] != commitments() or lock["code"] != code_identity(TRAIN_CODE)
            or lock["registered"] != preregistration()):
        raise ValueError("Run inputs changed")
    result = {"alias": alias, "attempt": attempt, "prior": lock_hash,
              "checkpoint": params, "epochs": epoch_info, "updates": total, "logs": logs,
              "skipped_updates": 0, "mining": mining, "peak_process_GiB": peak_rss()/2**30,
              "peak_gpu_reserved_MiB": torch.cuda.max_memory_reserved()/2**20,
              "peak_gpu_allocated_MiB": torch.cuda.max_memory_allocated()/2**20,
              "seconds": time.perf_counter() - wall, "finished": True, "release": False}
    print("training receipt", write(records / "training.json", sign_local(result)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("alias", choices=read(CONFIGS / "pilot.json")["backbone_priority"])
    train(parser.parse_args().alias)
