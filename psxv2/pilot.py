"""Synthetic, full-length CUDA gate. No split or target model is consulted."""
from __future__ import annotations

import argparse
import gc
import io
import math
import platform
from time import perf_counter

import psutil
import torch

from .artifacts import CONFIGS, REPORTS, read, sha, sha_path, write
from .backbone import cuda_observation, optimizer, routed_logits, seed_all, seed_model


def peak_rss() -> int:
    proc = psutil.Process()
    return sum(getattr(p.memory_info(), "peak_wset", p.memory_info().rss)
               for p in [proc, *proc.children(recursive=True)] if p.is_running())


def tick() -> float:
    torch.cuda.synchronize()
    return perf_counter()


def bench(alias, cfg, precision, micro, checkpointing, probe):
    seed_all(cfg["seed"])
    device = cuda_observation()
    if precision == "bf16" and not device["bf16_supported"]:
        raise ValueError("BF16 unsupported")
    dtype = torch.bfloat16 if precision == "bf16" else torch.float16
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    model = seed_model(alias, checkpointing)
    params = sum(p.numel() for p in model.parameters())
    opt = optimizer(model, cfg["step_lr"])
    scale = torch.amp.GradScaler("cuda", enabled=dtype == torch.float16, init_scale=256)
    batch = cfg["eff_batch"]
    if batch % micro:
        raise ValueError("Effective batch must be divisible by microbatch")
    steps = batch // micro
    x = torch.randint(200, min(model.config.vocab_size - 1, 29500),
                      (batch, cfg["length"]), device="cuda")
    mask = torch.ones_like(x)
    y = torch.arange(batch, device="cuda") % 2
    indirect = (torch.arange(batch, device="cuda") % 4) >= 2
    data_hash = sha(x.cpu().numpy().tobytes() + y.cpu().numpy().tobytes())
    norms = []
    losses = []

    def update():
        opt.zero_grad(set_to_none=True)
        loss_sum = torch.zeros((), dtype=torch.float32, device="cuda")
        for pos in range(0, batch, micro):
            sl = slice(pos, pos + micro)
            with torch.autocast("cuda", dtype=dtype):
                logits = routed_logits(model, x[sl], mask[sl], indirect[sl])
                loss = torch.nn.functional.cross_entropy(logits, y[sl]) / steps
            scale.scale(loss).backward()
            loss_sum += loss.detach()
        scale.unscale_(opt)
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        previous = scale.get_scale()
        scale.step(opt)
        scale.update()
        value = loss_sum.item()
        if not math.isfinite(value) or scale.get_scale() < previous:
            raise FloatingPointError("Overflow, skipped update or nonfinite loss")
        norms.append(norm.item())
        losses.append(value)
        return value

    def infer():
        with torch.inference_mode(), torch.autocast("cuda", dtype=dtype):
            return routed_logits(model, x[:micro], mask[:micro], indirect[:micro])

    print(f"device={device} model={alias} params={params} {precision=} {micro=}", flush=True)
    warm = cfg["fp16_check_steps"] if probe else cfg["warmup"]
    start = tick()
    for _ in range(warm):
        update()
    warm_secs = tick() - start
    rates = []
    measured = 0
    start = tick()
    seconds = 0.
    if not probe:
        while measured < cfg["measured"] or seconds < cfg["seconds"]:
            begin = tick()
            for _ in range(cfg["block"]):
                update()
            end = tick()
            measured += cfg["block"]
            seconds = end - start
            rates.append(cfg["block"] * batch / (end - begin))
            print(f"steps={measured} seconds={seconds:.2f} seq/s={rates[-1]:.2f}", flush=True)
    model.eval()
    predicted = infer()
    if not torch.isfinite(predicted).all().item():
        raise FloatingPointError("Invalid inference")
    start = tick()
    count, elapsed = 0, 0.
    target = 2 if probe else cfg["inference_seconds"]
    while elapsed < target:
        for _ in range(8):
            logits = infer()
            count += micro
        if not torch.isfinite(logits).all().item():
            raise FloatingPointError("Nonfinite inference")
        elapsed = tick() - start
    restore = None
    if not probe:
        # The serialized disposable checkpoint never leaves memory.
        model.train()
        state = io.BytesIO()
        torch.save({"model": model.state_dict(), "optimizer": opt.state_dict(),
                    "cuda": torch.cuda.get_rng_state(), "cpu": torch.get_rng_state(),
                    "scaler": scale.state_dict()}, state)
        checkpoint_digest = sha(state.getbuffer())
        reference_loss = update()
        reference = next(model.parameters()).detach().flatten()[:128].cpu().clone()
        state.seek(0)
        saved = torch.load(state, weights_only=True, map_location="cpu")
        state.close()
        model.load_state_dict(saved["model"])
        opt.load_state_dict(saved["optimizer"])
        scale.load_state_dict(saved["scaler"])
        torch.cuda.set_rng_state(saved["cuda"])
        torch.set_rng_state(saved["cpu"])
        del saved
        actual_loss = update()
        restored = next(model.parameters()).detach().flatten()[:128].cpu()
        restore = {"state_sha256": checkpoint_digest, "next_step_loss": actual_loss,
                   "original_loss": reference_loss,
                   "matches": actual_loss == reference_loss and torch.equal(restored, reference)}
    result = {
        "alias": alias, "precision": precision, "device": device, "parameters": params,
        "python": platform.python_version(), "torch_threads": torch.get_num_threads(),
        "pilot_config_sha256": sha_path(CONFIGS / "pilot.json"),
        "model_receipt_sha256": sha_path(REPORTS / "models" / (alias + ".json")),
        "model_lock_sha256": sha_path(CONFIGS / "models.json"), "input_sha256": data_hash,
        "microbatch": micro, "accumulation": steps, "effective_batch": batch,
        "gradient_checkpointing": checkpointing, "length": cfg["length"],
        "probe": probe, "warmup_updates": warm, "warmup_seconds": warm_secs,
        "timed_train_seconds": seconds, "timed_updates": measured,
        "train_sequences_per_s": measured * batch / seconds if seconds else None,
        "block_rates": rates, "inference_seconds": elapsed, "inference_examples": count,
        "inference_sequences_per_s": count / elapsed, "min_loss": min(losses),
        "max_loss": max(losses), "max_grad_norm": max(norms), "restore": restore,
        "peak_gpu_reserved_MiB": torch.cuda.max_memory_reserved() / 2**20,
        "peak_gpu_allocated_MiB": torch.cuda.max_memory_allocated() / 2**20,
        "peak_process_GiB": peak_rss() / 2**30, "skipped_updates": 0,
    }
    result["stable"] = (result["peak_gpu_reserved_MiB"] <= cfg["peak_gpu_MiB"]
                        and result["peak_process_GiB"] <= cfg["peak_ram_GiB"])
    result["gate_passed"] = bool(not probe and result["stable"] and restore["matches"]
                                 and min(rates) >= cfg["minimum_seq_s"])
    if rates:
        result["seconds_at_393216_examples_plus_25pct"] = 393216 * 1.25 / min(rates)
    return result


def main():
    cfg = read(CONFIGS / "pilot.json")
    cli = argparse.ArgumentParser()
    cli.add_argument("model", choices=cfg["backbone_priority"])
    cli.add_argument("--micro", type=int, default=4, choices=(1, 2, 4))
    cli.add_argument("--precision", choices=("bf16", "fp16"), default=cfg["precision"])
    cli.add_argument("--checkpointing", action="store_true")
    cli.add_argument("--probe", action="store_true")
    args = cli.parse_args()
    name = f"{args.model}_{args.precision}_m{args.micro}" + ("_gc" if args.checkpointing else "")
    folder = REPORTS / "pilots"
    path = folder / (name + ("_probe" if args.probe else "") + ".json")
    torch.set_num_threads(4)
    try:
        result = bench(args.model, cfg, args.precision, args.micro, args.checkpointing, args.probe)
    except Exception as exc:
        write(path, {"model": args.model, "args": vars(args), "gate_passed": False,
                     "error_type": type(exc).__name__, "error": str(exc)[:500],
                     "peak_gpu_reserved_MiB": torch.cuda.max_memory_reserved() / 2**20})
        raise
    print(result)
    print("receipt", write(path, result), flush=True)
    if not (result["stable"] if args.probe else result["gate_passed"]):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
