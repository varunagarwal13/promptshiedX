"""Deterministic shape-bucketed inference. One CUDA model per process."""
from __future__ import annotations

from collections import defaultdict

import numpy as np
import torch

from .artifacts import LOCAL, REPORTS, model_root, read, sha_path, verify
from .backbone import load_model, routed_logits, seed_all, tokenizer
from .protocol import hardware_passed, verify_local
from .scoring import Engine
from .stack import Stack
from .windows import Encoder

INFERENCE_BATCH = 8


def configure(seed=17):
    torch.set_num_threads(4)
    seed_all(seed)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False


def pack(inputs, width, pad, *, rows=None):
    """Attention is determined by length, never by token value."""
    dim = rows or len(inputs)
    data = np.full((dim, width), pad, dtype=np.int64)
    lengths = np.zeros(dim, dtype=np.int32)
    routes = np.zeros(dim, dtype=bool)
    for i, (route, ids) in enumerate(inputs):
        if not 0 < len(ids) <= width:
            raise ValueError("Unrepresentable model input")
        data[i, :len(ids)] = ids
        lengths[i] = len(ids)
        routes[i] = route
    if dim > len(inputs):
        # Preserve the same batch shape for one-by-one and batched execution.
        data[len(inputs):] = data[0]
        lengths[len(inputs):] = lengths[0]
        routes[len(inputs):] = routes[0]
    mask = (np.arange(width)[None, :] < lengths[:, None]).astype(np.int64)
    return tuple(torch.from_numpy(a).to("cuda") for a in (data, mask, routes))


class Predict:
    def __init__(self, model, pad, *, baseline=False):
        self.model, self.pad, self.baseline = model, pad, baseline
        if baseline and (model.config.num_labels != 2 or model.config.id2label[1] != "INJECTION"):
            raise ValueError("Unknown frozen class mapping")
        if not baseline and model.config.id2label != {
                 0: "D_SAFE", 1: "D_INJECTION", 2: "I_SAFE", 3: "I_INJECTION"}:
            raise ValueError("Wrong routing checkpoint")

    @torch.inference_mode()
    def __call__(self, inputs):
        # Full fp32 at evaluation for both backbones. A single model is reused
        # during mining, and its original train/eval state is restored.
        previous = self.model.training
        self.model.eval()
        try:
            batches = defaultdict(list)
            for j, (_, ids) in enumerate(inputs):
                width = 32 * ((len(ids) + 31) // 32)
                if width > (512 if self.baseline else 256):
                    raise ValueError("Unaccounted truncation")
                batches[width].append(j)
            scores = np.empty(len(inputs), dtype=np.float64)
            for width, order in sorted(batches.items()):
                for i in range(0, len(order), INFERENCE_BATCH):
                    indices = order[i:i + INFERENCE_BATCH]
                    x, mask, routes = pack([inputs[j] for j in indices], width, self.pad,
                                            rows=INFERENCE_BATCH)
                    if self.baseline:
                        z = self.model(input_ids=x, attention_mask=mask).logits
                    else:
                        z = routed_logits(self.model, x, mask, routes)
                    values = (z[:, 1] - z[:, 0])[:len(indices)]
                    scores[indices] = values.float().cpu().numpy()
            if not np.isfinite(scores).all():
                raise FloatingPointError("Invalid logits")
            return scores
        finally:
            self.model.train(previous)


def checkpoint_dir(alias):
    if alias not in {"modern", "base", "small", "distil"}:
        raise ValueError("Unknown trainable encoder")
    return LOCAL / "runs" / alias / "checkpoint"


def load_checkpoint(alias):
    hardware_passed(alias)
    root = checkpoint_dir(alias)
    record = verify_local(read(REPORTS / "runs" / alias / "training.json"))
    if record["alias"] != alias or not record["finished"] or record["skipped_updates"]:
        raise ValueError("Invalid training receipt")
    verify(root, record["checkpoint"])
    return load_model(root, trainable=False).to("cuda")


def engine_for(alias, *, frozen=False, unstacked=False, live_model=None):
    hardware_passed(alias)
    enc = Encoder(tokenizer(model_root(alias)))
    if frozen:
        reference = model_root("protectai")
        model = load_model(reference, trainable=False).to("cuda")
        tok = tokenizer(reference)
        tok.backend_tokenizer.no_truncation()
        tok.backend_tokenizer.no_padding()
        return Engine(enc, Predict(model, tok.pad_token_id, baseline=True), reference=tok)
    model = live_model if live_model is not None else load_checkpoint(alias)
    stack = None
    if not unstacked:
        record = verify_local(read(REPORTS / "runs" / alias / "stack.json"))
        if (record["alias"] != alias or record["training_sha256"] !=
                sha_path(REPORTS / "runs" / alias / "training.json")):
            raise ValueError("Witness stack is not bound to weights")
        stack = Stack(**record["stack"])
    return Engine(enc, Predict(model, enc.pad), stack)
