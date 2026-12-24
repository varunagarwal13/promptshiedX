"""Pure-PyTorch LoRA SpanNet backbones (ModernBERT-base & DeBERTa-v3-base) for PromptShieldX v5.

No peft or accelerate dependency. Reuses psxv2 tokenizer/Encoder/window utilities and
keeps all frozen v4 code untouched.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file, save_file
from torch import nn
from transformers import AutoConfig, AutoModel

from psxv2.artifacts import ROOT, model_root, sha_path
from psxv2.backbone import seed_all, tokenizer
from psxv2.windows import Encoder, starts

CONTEXT = 508
STRIDE = 254
MAX_TOKENS = 8192
CKPT_DIR = ROOT / "v5_artifacts" / "checkpoints"
SCORE_DIR = ROOT / "v5_artifacts" / "scores"


def require(ok: bool, msg: str):
    if not ok:
        raise ValueError(msg)


def setup_deterministic(seed: int):
    torch.set_num_threads(1)
    seed_all(seed)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("BF16 CUDA device required")


class Adapter(nn.Module):
    """Pure-PyTorch low-rank residual update (B zero-initialized)."""
    def __init__(self, base: nn.Linear, rank: int):
        super().__init__()
        self.base = base
        self.a = nn.Linear(base.in_features, rank, bias=False)
        self.b = nn.Linear(rank, base.out_features, bias=False)
        nn.init.zeros_(self.b.weight)

    def forward(self, x):
        return self.base(x) + self.b(self.a(x))


class _HeadMixin:
    def _init_heads(self, hidden: int):
        self.local = nn.Sequential(
            nn.Linear(hidden, 256), nn.GELU(), nn.LayerNorm(256), nn.Linear(256, 1)
        )
        self.document = nn.Sequential(
            nn.Linear(hidden * 3, 256), nn.GELU(), nn.LayerNorm(256), nn.Linear(256, 1)
        )

    def _pool_heads(self, rep, content):
        logits = self.local(rep).squeeze(-1).float()
        visible = logits.masked_fill(~content, -torch.inf)
        attention = torch.softmax(visible, dim=-1)
        avg = content.float() / content.sum(-1, keepdim=True).clamp_min(1.0)
        pooled = torch.bmm(torch.stack((attention, avg), dim=1).to(rep.dtype), rep)
        doc = self.document(torch.cat((rep[:, 0], pooled.flatten(1)), dim=1)).squeeze(-1)
        return doc.float(), logits

    def trained(self):
        return {k: v for k, v in self.named_parameters() if v.requires_grad}


class ModernSpanNet(nn.Module, _HeadMixin):
    def __init__(self, path: Path, rank: int = 16):
        super().__init__()
        cfg = AutoConfig.from_pretrained(path, local_files_only=True, trust_remote_code=False)
        cfg.reference_compile = False
        self.encoder = AutoModel.from_pretrained(
            path, config=cfg, attn_implementation="sdpa", local_files_only=True,
            trust_remote_code=False, weights_only=True,
        ).requires_grad_(False)
        require(len(self.encoder.layers) == 22 and cfg.hidden_size == 768, "Unexpected ModernBERT config")
        self.rank = rank
        for block in self.encoder.layers:
            for layer, attr in (
                (block.attn, "Wqkv"), (block.attn, "Wo"),
                (block.mlp, "Wi"), (block.mlp, "Wo"),
            ):
                setattr(layer, attr, Adapter(getattr(layer, attr), rank))
        self._init_heads(cfg.hidden_size)

    def forward(self, ids, mask, content):
        rep = self.encoder(input_ids=ids, attention_mask=mask).last_hidden_state
        return self._pool_heads(rep, content)


class DebertaSpanNet(nn.Module, _HeadMixin):
    def __init__(self, path: Path, rank: int = 16):
        super().__init__()
        cfg = AutoConfig.from_pretrained(path, local_files_only=True, trust_remote_code=False)
        self.encoder = AutoModel.from_pretrained(
            path, config=cfg, local_files_only=True, trust_remote_code=False,
        ).requires_grad_(False)
        require(len(self.encoder.encoder.layer) == 12 and cfg.hidden_size == 768, "Unexpected DeBERTa config")
        self.rank = rank
        for layer in self.encoder.encoder.layer:
            for parent, attr in (
                (layer.attention.self, "query_proj"),
                (layer.attention.self, "key_proj"),
                (layer.attention.self, "value_proj"),
                (layer.attention.output, "dense"),
                (layer.intermediate, "dense"),
                (layer.output, "dense"),
            ):
                setattr(parent, attr, Adapter(getattr(parent, attr), rank))
        self._init_heads(cfg.hidden_size)

    def forward(self, ids, mask, content):
        rep = self.encoder(input_ids=ids, attention_mask=mask).last_hidden_state
        return self._pool_heads(rep, content)


def build_backbone(family: str, rank: int = 16):
    if family == "modern":
        path = model_root("modern")
        enc = Encoder(tokenizer(path))
        model = ModernSpanNet(path, rank=rank)
        return enc, model, path
    if family == "deberta":
        path = model_root("base")
        enc = Encoder(tokenizer(path))
        model = DebertaSpanNet(path, rank=rank)
        return enc, model, path
    raise ValueError(f"Unknown backbone family: {family}")


@dataclass(frozen=True, slots=True)
class Reading:
    ids: tuple[int, ...]
    offsets: tuple[tuple[int, int], ...]


def readings(enc: Encoder, text: str, group: str, *, max_tokens: int = MAX_TOKENS):
    require(group in ("D", "R", "P", "H"), f"Unknown route: {group}")
    marker = enc.direct if group == "D" else enc.indirect
    data = enc.backend.encode(text, add_special_tokens=False)
    indices, offsets = data.ids, data.offsets
    if not indices:
        # Guard empty/whitespace-only inputs defensively
        indices = [enc.pad]
        offsets = [(0, 0)]
    if len(indices) > max_tokens:
        indices = indices[:max_tokens]
        offsets = offsets[:max_tokens]
    n = len(indices)
    for pos in starts(n, width=CONTEXT, hop=STRIDE):
        ids = (enc.cls, marker, enc.sep, *indices[pos:pos + CONTEXT], enc.sep)
        yield Reading(ids, tuple(offsets[pos:pos + CONTEXT]))


def pack(inputs, width: int, rows: int, pad: int):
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


def summarize(logits, mask):
    masked = logits.masked_fill(~mask, -torch.inf)
    counts = mask.float().sum(1).clamp_min(1.0)
    return torch.logsumexp(masked, 1) - counts.log(), masked.amax(1)


def save_adapter(model, path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    tensors = {k: p.detach().cpu().contiguous() for k, p in sorted(model.trained().items())}
    save_file(tensors, str(path))
    return sha_path(path)


def load_adapter(model, path: Path):
    named = model.trained()
    data = load_file(str(path), device="cpu")
    require(set(data) == set(named), f"Adapter key mismatch for {path.name}")
    with torch.no_grad():
        for k, p in named.items():
            require(data[k].shape == p.shape and data[k].dtype == p.dtype, f"Adapter shape mismatch: {k}")
            p.copy_(data[k])
    return model


@torch.inference_mode()
def score_batch_v5(enc: Encoder, model, requests: list[tuple[str, str]], *, max_batch_tokens: int = 4096):
    """Deterministic FP32 inference returning (N, 3) [doc, mass, peak]."""
    batches = defaultdict(list)
    for i, (group, text) in enumerate(requests):
        for entry in readings(enc, text, group):
            width = 32 * ((len(entry.ids) + 31) // 32)
            batches[width].append((i, entry.ids))
    result = np.full((len(requests), 3), -np.inf, dtype=np.float64)
    for width, jobs in sorted(batches.items()):
        size = max(1, min(32, max_batch_tokens // width))
        for start in range(0, len(jobs), size):
            batch = jobs[start:start + size]
            ids, attn, body = pack([item for _, item in batch], width, len(batch), enc.pad)
            doc, logits = model(ids, attn, body)
            prediction = torch.stack((doc, *summarize(logits, body)), dim=1)
            values = prediction.cpu().numpy()
            for (j, _), v in zip(batch, values, strict=True):
                result[j] = np.maximum(result[j], v)
    require(np.isfinite(result).all(), "Non-finite v5 prediction")
    return result


@torch.inference_mode()
def probe_batch_v5(
    enc: Encoder,
    model,
    requests: list[tuple[str, str]],
    *,
    max_batch_tokens: int = 4096,
) -> list[tuple[float, list[tuple[int, int]], list[float]]]:
    """Deterministic FP32 inference returning (doc_logit, char_offsets, token_probs) per request."""
    batches = defaultdict(list)
    doc_scores = [-float("inf")] * len(requests)
    span_probs: list[dict[tuple[int, int], float]] = [{} for _ in requests]
    for i, (group, text) in enumerate(requests):
        n_chars = len(text)
        for entry in readings(enc, text, group):
            width = 32 * ((len(entry.ids) + 31) // 32)
            batches[width].append((i, entry, n_chars))
    for width, jobs in sorted(batches.items()):
        size = max(1, min(32, max_batch_tokens // width))
        for start in range(0, len(jobs), size):
            batch = jobs[start:start + size]
            ids, attn, body = pack([r.ids for _, r, _ in batch], width, len(batch), enc.pad)
            doc, logits = model(ids, attn, body)
            d_vals = doc.cpu().numpy()
            t_probs = torch.sigmoid(logits).cpu().numpy()
            for (idx, r, n_chars), dval, probs in zip(batch, d_vals, t_probs, strict=True):
                if float(dval) > doc_scores[idx]:
                    doc_scores[idx] = float(dval)
                row_map = span_probs[idx]
                for (a, b), p in zip(r.offsets, probs[3:3 + len(r.offsets)], strict=True):
                    if 0 <= a < b <= n_chars:
                        pf = float(p)
                        prev = row_map.get((a, b), -1.0)
                        if pf > prev:
                            row_map[(a, b)] = pf
    out = []
    for i in range(len(requests)):
        pairs = sorted(span_probs[i].items())
        out.append((doc_scores[i], [ab for ab, _ in pairs], [p for _, p in pairs]))
    return out
