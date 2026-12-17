"""Frozen Phase 2.5 adapter and external controls. No fitting code is called."""
from __future__ import annotations

import math
import re
from types import SimpleNamespace

import torch
import yaml
from safetensors.torch import load_file
from transformers import DebertaV2Config, DebertaV2ForSequenceClassification, PreTrainedTokenizerFast

from psxv2.artifacts import ROOT, canonical, model_root, read, sha, sha_path
from psxv2.backbone import load_model, tokenizer
from psxv2.inference import Predict, configure, engine_for
from psxv2.observations import REFERENCE, common_reference, exact
from psxv2.scoring import Engine
from psxv2.windows import Encoder
from psx25.base import signed
from psx25.calibrate import verify_thresholds
from psx25.features import view_block
from psx25.fit import FIT_MAPS
from psx25.fusion import METHODS, predict, recipe
from psx25.train import checkpoint
from .fetch import CONF, STORE, OUT, require
from .linear import Linear

RULES = ROOT / "app" / "modules" / "rules" / "injection_patterns.yaml"
EXTERNAL = ("no_defense", "keywords", "tfidf", "deepset", "piguard")
FIRST, LOCAL = REFERENCE


def verify_models():
    meta = read(OUT / "models.json")
    require(meta["plan"] == sha_path(CONF/"models.json"), "Model schedule changed")
    for key, (repo, version, _) in read(CONF/"models.json").items():
        record = meta["sources"][key]
        require(record["repo"] == repo and record["revision"] == version, "Unpinned weights")
        base = STORE / "models" / key
        require({path.name for path in base.iterdir() if path.suffix != ".part"}
                == set(record["files"]), "Unverified local tokenizer or config")
        for name, data in record["files"].items():
            require(sha_path(base/name) == data["sha256"], "External model drift")
    return meta


class PigHead(DebertaV2ForSequenceClassification):
    """Local implementation of the published first-token readout. No Hub imports."""
    def forward(self, input_ids, attention_mask):
        out = self.deberta(input_ids=input_ids, attention_mask=attention_mask,
                           output_hidden_states=False)
        return SimpleNamespace(logits=self.classifier(out.last_hidden_state[:, 0, :]))


def external(alias, encoder):
    folder = STORE/"models"/alias
    if alias == "piguard":
        config = read(folder/"config.json")
        require(config["id2label"] == {"0": "benign", "1": "injection"}
                and config["model_type"] == "piguard", "Wrong PIGuard output")
        config.pop("auto_map", None)
        config.pop("model_type")
        settings = DebertaV2Config.from_dict(config)
        settings._attn_implementation = "eager"
        model = PigHead(settings)
        weights = load_file(str(folder/"model.safetensors"), device="cpu")
        model.load_state_dict(weights, strict=True)
        del weights
        model.requires_grad_(False).eval()
        model.config.id2label = {0: "BENIGN", 1: "INJECTION"}
        tok = PreTrainedTokenizerFast(tokenizer_file=str(folder/"tokenizer.json"),
                                      cls_token="[CLS]", sep_token="[SEP]", pad_token="[PAD]",
                                      unk_token="[UNK]", mask_token="[MASK]")
    elif alias == "deepset":
        model, tok = load_model(folder, trainable=False), tokenizer(folder)
    else:
        raise ValueError(alias)
    require(model.config.id2label[1] == "INJECTION" and tok.pad_token_id == model.config.pad_token_id
            and (tok.cls_token_id, tok.sep_token_id) == (1, 2)
            and max(tok.get_vocab().values()) < model.get_input_embeddings().num_embeddings,
            "Class or token mapping changed")
    tok.backend_tokenizer.no_padding()
    tok.backend_tokenizer.no_truncation()
    return Engine(encoder, Predict(model.to("cuda"), tok.pad_token_id, baseline=True),
                  reference=tok, capacity=1024)


class Observed(Engine):
    """Copy the highest scoring candidate from the actual scan, without a second scan."""
    def scans(self, plans):
        scans = super().scans(plans)
        self.top = []
        for scan in scans:
            high = max(scan.opportunities, key=lambda o: o.u)
            self.top.append({"intervals": high.window.intervals, "family": high.window.family,
                             "margin": exact(high.u)})
        return scans


def boundary_scores(ref, plans, locals_):
    """All literal PSX boundary windows plus the same local control, taking the max."""
    batch, at = [], {}
    for j, plan in enumerate(plans):
        for w in plan.joint:
            require(not any(w.gaps) and w.relation == "consumed", "Unexpected ordering")
            at.setdefault(j, []).append(len(batch))
            batch.append(ref._input(plan, w))
    logits = ref.batches.many(batch)
    return {j: max([locals_[j][0], *(logits[k] for k in idx)]) for j, idx in at.items()}


class Models:
    def __init__(self):
        cfg = read(CONF/"study.json")
        verify_models()
        self.cutoffs = verify_thresholds()
        self.maps = signed(FIT_MAPS)["maps"]
        self.spec = recipe()
        configure(cfg["seed"])
        self.linear = Linear()
        self.rules = [(re.compile(r["pattern"]), int(r["severity"]))
                      for r in yaml.safe_load(RULES.read_text("utf8"))]
        require(len(self.rules) == 15, "Rules changed")
        require(torch.cuda.is_available(), "Offline GPU unavailable")
        enc = Encoder(tokenizer(model_root("modern")))
        model = load_model(checkpoint(3), trainable=False).to("cuda")
        self.modern = Observed(enc, Predict(model, enc.pad), capacity=8192)
        self.ref = engine_for("modern", frozen=True)
        self.ref.batches.capacity = 8192
        self.extra = {k: external(k, enc) for k in ("deepset", "piguard")}
        engines = [self.modern, self.ref, *self.extra.values()]
        require(all(not x.batches.predict.model.training and
                    all(not p.requires_grad for p in x.batches.predict.model.parameters())
                    for x in engines), "Non-frozen encoder")
        self.info = {"device": torch.cuda.get_device_name(), "torch": str(torch.__version__),
                     "cuda": torch.version.cuda, "rule_count": len(self.rules),
                     "linear_width": len(self.linear.coef),
                     "linear_threshold": self.linear.threshold,
                     "parameters": {k: sum(p.numel() for p in e.batches.predict.model.parameters())
                                    for k, e in zip(("modern", "protectai", *self.extra), engines,
                                                    strict=True)}}

    def standard(self, docs):
        outputs = [{"no_defense": 0., "keywords": float(max(
            (sev for rx, sev in self.rules if rx.search(d.text)), default=0))}
                    for d in docs]
        for row, value in zip(outputs, self.linear.predict([d.text for d in docs]), strict=True):
            row["tfidf"] = float(value)
        for key, engine in self.extra.items():
            for row, value in zip(outputs, engine.native(docs), strict=True):
                row[key] = value
        return [{k: exact(v) for k, v in row.items()} for row in outputs]

    def views(self, plans):
        if not plans:
            return []
        modern = view_block(self.modern, plans)
        extra = view_block(self.ref, plans)
        native = self.ref.native([p.doc for p in plans])
        local = common_reference(self.ref, plans)
        boundaries = boundary_scores(self.ref, plans, local)
        out = []
        for j, (p, view, specialist, high) in enumerate(zip(plans, modern, extra,
                                                           self.modern.top, strict=True)):
            require(view["local_sha256"] == specialist["local_sha256"] and
                    view["modern"]["full"]["signature"] == specialist["specialist"]["full"]["signature"],
                    "Different offsets")
            view["specialist"] = specialist["specialist"]
            view["scores"] = {FIRST: exact(native[j]), LOCAL: exact(local[j][0])}
            g = p.doc.group
            scores = {key: predict(view, g, self.maps, self.spec, key) for key in METHODS}
            if j in boundaries:
                scores["boundary"] = boundaries[j]
            require(all(math.isfinite(v) for v in scores.values()), "Invalid score")
            out.append({"g": g, "digest": p.doc.digest, "tokens": view["tokens"],
                        "cuts": view["cuts"], "overflow": local[j][1], "top": high,
                        "evidence": sha(canonical(view)), "local_sha256": view["local_sha256"],
                        "m_raw": view["modern"]["main"], "opportunities": view["modern"]["counts"],
                        "scores": {key: exact(v) for key, v in scores.items()}})
        return out
