"""Span-supervised development encoder. Neither the logit path nor the tokenizer sees gold spans."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
from torch import nn
from transformers import AutoConfig, AutoModel

from psxv2.artifacts import ROOT, canonical, model_root, sha, sha_path
from psxv2.backbone import cuda_observation, seed_all, tokenizer
from psxv2.windows import Encoder, starts

DEV = ROOT / "results" / "v4_dev"
CODE = ROOT / "psxv4"
LOCAL = DEV / "work"
REG = CODE / "ROUND3.md"
WEIGHTS = DEV / "round3_span.safetensors"
SEED = 4107
RANK = 16
CONTEXT = 508
STRIDE = 254


def setup():
    torch.set_num_threads(1)
    seed_all(SEED)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    device = cuda_observation()
    if not device["bf16_supported"]:
        raise RuntimeError("BF16 CUDA device required")
    return device


def require(ok, message):
    if not ok:
        raise ValueError(message)


def immutable(path: Path, buf: bytes):
    """Never replace evidence during replay. Compare bytes before returning."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        require(sha_path(path) == sha(buf), f"Replay changed {path.name}")
    else:
        with path.open("xb") as fp:
            fp.write(buf)
    return sha(buf)


def record(name, data):
    return immutable(DEV / name, canonical(data) + b"\n")


class Adapter(nn.Module):
    """Low-rank residual update to one projection. B starts at zero."""
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.a = nn.Linear(base.in_features, RANK, bias=False)
        self.b = nn.Linear(RANK, base.out_features, bias=False)
        nn.init.zeros_(self.b.weight)

    def forward(self, x):
        return self.base(x) + self.b(self.a(x))


class SpanNet(nn.Module):
    def __init__(self, path):
        super().__init__()
        cfg = AutoConfig.from_pretrained(path, local_files_only=True, trust_remote_code=False)
        cfg.reference_compile = False
        self.encoder = AutoModel.from_pretrained(
            path, config=cfg, attn_implementation="sdpa", local_files_only=True,
            trust_remote_code=False, weights_only=True,
        ).requires_grad_(False)
        require(len(self.encoder.layers) == 22 and cfg.hidden_size == 768, "Wrong encoder")
        for block in self.encoder.layers:
            for layer, attr in ((block.attn, "Wqkv"), (block.attn, "Wo"),
                                (block.mlp, "Wi"), (block.mlp, "Wo")):
                setattr(layer, attr, Adapter(getattr(layer, attr)))
        self.local = nn.Sequential(nn.Linear(768, 256), nn.GELU(), nn.LayerNorm(256),
                                   nn.Linear(256, 1))
        self.document = nn.Sequential(nn.Linear(768 * 3, 256), nn.GELU(), nn.LayerNorm(256),
                                      nn.Linear(256, 1))

    def forward(self, ids, mask, content):
        rep = self.encoder(input_ids=ids, attention_mask=mask).last_hidden_state
        logits = self.local(rep).squeeze(-1).float()
        visible = logits.masked_fill(~content, -torch.inf)
        attention = torch.softmax(visible, dim=-1)
        avg = content.float() / content.sum(-1, keepdim=True)
        pooled = torch.bmm(torch.stack((attention, avg), dim=1).to(rep.dtype), rep)
        doc = self.document(torch.cat((rep[:, 0], pooled.flatten(1)), dim=1)).squeeze(-1)
        return doc.float(), logits

    def trained(self):
        return {k: v for k, v in self.named_parameters() if v.requires_grad}


@dataclass(frozen=True, slots=True)
class Reading:
    ids: tuple[int, ...]
    offsets: tuple[tuple[int, int], ...]


def readings(enc, text: str, group: str):
    """Encode visible consumer order. The route is the only request metadata."""
    require(group in ("D", "R", "P", "H"), "Unknown route")
    marker = enc.direct if group == "D" else enc.indirect
    data = enc.backend.encode(text, add_special_tokens=False)
    indices, offsets = data.ids, data.offsets
    n = len(indices)
    require(0 < n <= 8192 and len(offsets) == n, "Invalid token footprint")
    for pos in starts(n, width=CONTEXT, hop=STRIDE):
        ids = (enc.cls, marker, enc.sep, *indices[pos:pos + CONTEXT], enc.sep)
        yield Reading(ids, tuple(offsets[pos:pos + CONTEXT]))


def pack(inputs, width, rows, pad):
    require(0 < len(inputs) <= rows and max(map(len, inputs)) <= width <= 512, "Bad batch shape")
    ids = np.full((rows, width), pad, dtype=np.int64)
    lengths = np.zeros(rows, dtype=np.int64)
    for j in range(rows):
        item = inputs[j] if j < len(inputs) else inputs[0]
        ids[j, :len(item)] = item
        lengths[j] = len(item)
    idx = np.arange(width)[None, :]
    attention = idx < lengths[:, None]
    content = (idx >= 3) & (idx < lengths[:, None] - 1)
    return tuple(torch.from_numpy(v).to("cuda") for v in (ids, attention.astype(np.int64), content))


def load_span():
    from safetensors.torch import load_file
    from psxv2.artifacts import read
    receipt = read(DEV / "round3_fit.json")
    require(receipt["weights_sha256"] == sha_path(WEIGHTS) and
            sha_path(Path(__file__)) == receipt["code"]["span.py"], "Changed checkpoint or encoder")
    setup()
    path = model_root("modern")
    require(sha_path(path / "model.safetensors") == receipt["base_sha256"], "Changed base")
    enc = Encoder(tokenizer(path))
    model = SpanNet(path)
    named = model.trained()
    data = load_file(str(WEIGHTS), device="cpu")
    require(set(data) == set(named), "Missing or unrecognized adapters")
    with torch.no_grad():
        for k, p in named.items():
            require(data[k].shape == p.shape and data[k].dtype == p.dtype, "Adapter mismatch")
            p.copy_(data[k])
    return enc, model.requires_grad_(False).eval().to("cuda")


def summarize(logits, mask):
    """Point, evidence mass and peak margins. No annotation-derived positions."""
    masked = logits.masked_fill(~mask, -torch.inf)
    counts = mask.float().sum(1)
    return torch.logsumexp(masked, 1) - counts.log(), masked.amax(1)


@torch.inference_mode()
def score_batch(enc, model, requests):
    """FP32 deterministic inference. Return one score vector per (group, text)."""
    batches = defaultdict(list)
    for i, (group, text) in enumerate(requests):
        for entry in readings(enc, text, group):
            width = 32 * ((len(entry.ids) + 31) // 32)
            batches[width].append((i, entry.ids))
    result = np.full((len(requests), 3), -np.inf, dtype=np.float64)
    for width, jobs in sorted(batches.items()):
        size = min(32, 4096 // width)
        for start in range(0, len(jobs), size):
            batch = jobs[start:start + size]
            ids, attn, body = pack([item for _, item in batch], width, size, enc.pad)
            doc, logits = model(ids, attn, body)
            prediction = torch.stack((doc, *summarize(logits, body)), dim=1)
            values = prediction[:len(batch)].cpu().numpy()
            for (j, _), v in zip(batch, values, strict=True):
                result[j] = np.maximum(result[j], v)
    require(np.isfinite(result).all(), "Non-finite or missing contextual predictions")
    return result
