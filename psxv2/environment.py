"""Capture installed distribution RECORDs, device support and real CUDA training checks."""
from __future__ import annotations

import importlib.metadata as md
import platform
import subprocess
import sys

import psutil
import torch

from .artifacts import REPORTS, atomic, sha, write
from .backbone import cuda_observation, seed_all


def main():
    if sys.base_prefix == sys.prefix:
        raise RuntimeError("This gate requires an isolated Python environment.")
    seed_all(17)
    cuda = cuda_observation()
    tested = {}
    for name in ["bfloat16", "float16"]:
        dtype = getattr(torch, name)
        if dtype == torch.bfloat16 and not cuda["bf16_supported"]:
            tested[name] = {"supported": False}
            continue
        layer = torch.nn.Linear(256, 128).cuda()
        data = torch.randn(4, 256, device="cuda")
        opt = torch.optim.AdamW(layer.parameters(), lr=2e-5)
        initial = layer.weight.detach().clone()
        with torch.autocast("cuda", dtype=dtype):
            loss = layer(data).float().square().mean()
        loss.backward()
        if not torch.isfinite(layer.weight.grad).all():
            raise FloatingPointError(name)
        opt.step()
        with torch.inference_mode(), torch.autocast("cuda", dtype=dtype):
            result = layer(data)
        assert result.dtype == dtype and torch.isfinite(result).all()
        assert not torch.equal(layer.weight, initial)
        tested[name] = {"supported": True, "loss": loss.item(), "dtype": str(result.dtype)}
    dist = {}
    for package in md.distributions():
        record = package.read_text("RECORD")
        if not record:
            raise RuntimeError(f"Missing RECORD for {package.name}")
        dist[package.name.lower()] = {"version": package.version, "record_sha256": sha(record)}
    versions = "\n".join(f"{n}=={d['version']}" for n, d in sorted(dist.items()))
    buf = (versions + "\n").encode()
    atomic(REPORTS / "environment.lock.txt", buf)
    gpu = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=name,driver_version,memory.total,compute_cap",
         "--format=csv,noheader"], text=True).strip()
    obs = {"cuda": cuda, "gpu": gpu, "python": platform.python_version(),
           "memory_bytes": psutil.virtual_memory().total, "physical_cores": psutil.cpu_count(False),
           "os": platform.platform(), "optim_step": tested, "lock_sha256": sha(buf),
           "installed": dist}
    print({k: v for k, v in obs.items() if k != "installed"})
    print(write(REPORTS / "environment.json", obs))


if __name__ == "__main__":
    main()
