"""Offline encoder loading and common optimizer for pilot and final fit."""
from __future__ import annotations

import os
import random
from pathlib import Path

import numpy as np
import torch
from transformers import AutoConfig, AutoModelForSequenceClassification, AutoTokenizer

from .artifacts import model_root


def seed_all(seed: int) -> None:
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True)


def load_model(folder: Path, trainable: bool = True):
    cfg = AutoConfig.from_pretrained(folder, local_files_only=True, trust_remote_code=False)
    kind = cfg.model_type
    if trainable:
        cfg.num_labels = 4
        cfg.id2label = {0: "D_SAFE", 1: "D_INJECTION", 2: "I_SAFE", 3: "I_INJECTION"}
        cfg.label2id = {v: k for k, v in cfg.id2label.items()}
    if kind == "modernbert":
        cfg.reference_compile = False
    implementation = "sdpa" if kind in {"modernbert", "distilbert"} else "eager"
    model = AutoModelForSequenceClassification.from_pretrained(
        folder, config=cfg, attn_implementation=implementation, weights_only=True,
        local_files_only=True, trust_remote_code=False,
    )
    model.requires_grad_(trainable).train(trainable)
    return model


def routed_logits(model, ids, mask, indirect):
    """One contextual encoder, two independently optimized binary output heads."""
    out = model(input_ids=ids, attention_mask=mask).logits
    if out.shape != (len(ids), 4):
        raise ValueError("Expected a dual-route checkpoint")
    return torch.where(indirect.bool().unsqueeze(1), out[:, 2:], out[:, :2])


def tokenizer(path: Path):
    return AutoTokenizer.from_pretrained(path, local_files_only=True, use_fast=True,
                                         trust_remote_code=False)


def optimizer(model, lr: float):
    buckets = {True: [], False: []}
    for name, param in model.named_parameters():
        if param.requires_grad:
            buckets[param.ndim > 1 and "norm" not in name.lower()].append(param)
    return torch.optim.AdamW(
        [{"params": params, "weight_decay": 0.01 if decay else 0.}
         for decay, params in buckets.items() if params],
        lr=lr, betas=(0.9, 0.999), eps=1e-8, foreach=False, fused=True,
    )


def seed_model(alias: str, checkpointing: bool = False):
    model = load_model(model_root(alias))
    if checkpointing:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    return model.to("cuda")


def cuda_observation() -> dict:
    if not torch.cuda.is_available():
        raise RuntimeError("Actual CUDA kernels are required. No CPU fallback.")
    cap = torch.cuda.get_device_capability()
    build = torch.version.cuda
    if not build or tuple(map(int, build.split(".")[:2])) < (12, 8):
        raise RuntimeError("Requires a CUDA 12.8 or later torch build")
    torch.ones((32, 32), device="cuda").matmul(torch.ones((32, 32), device="cuda"))
    torch.cuda.synchronize()
    return {"available": True, "torch": str(torch.__version__), "runtime": build,
            "device": torch.cuda.get_device_name(), "capability": list(cap),
            "bf16_supported": torch.cuda.is_bf16_supported(including_emulation=False),
            "compiled_archs": torch.cuda.get_arch_list(),
            "total_MiB": torch.cuda.get_device_properties(0).total_memory / 2**20}
