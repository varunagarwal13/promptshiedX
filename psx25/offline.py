"""Offline validation adapter. No request listener, external tools or edits."""
from __future__ import annotations

import gc
import math
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass

import torch

from psxv2.artifacts import canonical, model_root, sha, sha_path
from psxv2.backbone import load_model, tokenizer
from psxv2.inference import Predict, configure, engine_for
from psxv2.native import POLICY, TASK
from psxv2.observations import REFERENCE, common_reference, exact, number
from psxv2.render_cache import Parsed
from psxv2.scoring import Engine
from psxv2.windows import Encoder, Plan

from .base import OUT, check, config, get_rows, save, signed
from .calibrate import CUTOFFS, verify_thresholds
from .evaluate import REPLAY, VALIDATION
from .features import view_block
from .fit import FIT_MAPS
from .fusion import coordinates, logit, recipe
from .scored import pairs
from .train import checkpoint

PROBE = OUT / "single_document.json"


@dataclass(frozen=True)
class Reading:
    mode: str
    group: str
    consumer_digest: str
    local_digest: str | None
    margin_hex: str
    decisions: dict
    terms_hex: dict
    reason: str | None


def decision(mode, group, digest, cutoffs, view, spec, maps):
    """Diagnostic only. A risk mark grants no authority and never rewrites text."""
    if mode not in ("solo", "fused"):
        raise PermissionError("No other operating modes")
    check(cutoffs and all(t.channel == group and t.alpha == a for a, t in cutoffs.items()),
          "Mismatched cutoffs")
    w = maps[mode][spec["routes"][group]]
    values = coordinates(view, spec, mode=mode)
    margin = logit(w, values)
    effects = {k: exact(v*w["weights"][k]) for k, v in values.items()}
    effects["intercept"] = exact(w["intercept"])
    decisions = {str(a): ("REVIEW" if t.alerts(margin) else "BELOW_THRESHOLD")
                 for a, t in cutoffs.items()}
    return Reading(mode, group, digest, view["local_sha256"], exact(margin), decisions, effects, None)


class OfflineFirewall:
    """Run one delivered, policy-bound IR through a selected frozen mode in memory.

    Only the caller that has verified the development manifests supplies documents.
    The guard receives neither gold spans nor labels. No endpoint accepts arbitrary files.
    """
    def __init__(self, mode):
        if mode not in ("solo", "fused"):
            raise PermissionError("Unsupported mode")
        self.mode = mode
        self.cutoffs = verify_thresholds()[mode]
        self.maps = signed(FIT_MAPS)["maps"]
        self.spec = recipe()
        enc = Encoder(tokenizer(model_root("modern")))
        self.modern = Engine(enc, Predict(load_model(checkpoint(3), trainable=False).to("cuda"),
                                          enc.pad), capacity=0)
        self.specialist = engine_for("modern", frozen=True) if mode == "fused" else None
        if self.specialist:
            self.specialist.batches.capacity = 0

    def assess(self, doc):
        group = doc.group
        if group not in self.cutoffs:
            raise PermissionError("Unsupported group")
        cutoffs = self.cutoffs[group]
        try:
            doc.validate()
            check(doc.policy_hash == POLICY and doc.task == TASK
                  and not doc.views.get("signed_delegation"), "Unregistered trust context")
            p = Plan(doc, self.modern.encoder)
            view, = view_block(self.modern, [p])
            if self.specialist is not None:
                extra, = view_block(self.specialist, [p])
                check(view["local_sha256"] == extra["local_sha256"]
                      and view["modern"]["full"]["signature"] == extra["specialist"]["full"]["signature"],
                      "Misaligned spans")
                view["specialist"] = extra["specialist"]
                native, = self.specialist.native([doc])
                (local, _), = common_reference(self.specialist, [p])
                view["scores"] = {REFERENCE[0]: exact(native), REFERENCE[1]: exact(local)}
            return decision(self.mode, group, doc.digest, cutoffs, view, self.spec, self.maps)
        except (ValueError, RuntimeError, FloatingPointError, KeyError, OverflowError, TypeError) as exc:
            return Reading(self.mode, group, doc.digest, None, "inf",
                           {str(a): "REVIEW" for a in cutoffs}, {}, type(exc).__name__)


def run():
    check(not PROBE.exists(), "Smoke evidence exists")
    replay = signed(REPLAY)
    check(replay["prior"] == sha_path(VALIDATION) and replay["identical"], "Assessment must be final")
    cfg = config()
    configure(cfg["fit"]["seed"])
    result = signed(VALIDATION)
    buckets = defaultdict(list)
    for r, item in pairs(get_rows("report"), "report", result["scores"]):
        buckets[r["g"]+"_"+item["case"]].append((r, item))
    check(len(buckets) == 5, "Missing presentation")
    entries = []
    for mode in ("solo", "fused"):
        firewall = OfflineFirewall(mode)
        check((firewall.specialist is None) == (mode == "solo"), "Unexpected inference path")
        counts = Counter()
        with Parsed("val_select") as cache:
            for label, candidates in sorted(buckets.items()):
                chosen = sorted(candidates, key=lambda p: sha("single|" + p[0]["id"]))[:8]
                check(len(chosen) == 8, "Empty probe")
                for row, item in chosen:
                    doc = cache.load(row, packet=item["case"] != "intact")
                    d = firewall.assess(doc)
                    v = item["views"][0]
                    same = (d.local_digest == v["local_sha256"] and d.margin_hex == v["scores"][mode])
                    check(d.reason is None and same and math.isfinite(number(d.margin_hex)),
                          "Unbatched reading differs")
                    decisions = {str(a): "REVIEW" if t.alerts(number(v["scores"][mode]))
                                 else "BELOW_THRESHOLD" for a, t in firewall.cutoffs[d.group].items()}
                    check(d.decisions == decisions, "Mismatched single-case intervention")
                    counts[label] += 1
                    entries.append({"id": row["id"], "case": item["case"], **asdict(d)})
        del firewall
        gc.collect()
        torch.cuda.empty_cache()
        print("verified", mode, dict(counts))
    check(len(entries) == 80, "Incomplete probe")
    info = {"scope": "post-assessment single-case consistency on signed Val-select only",
            "validation": sha_path(VALIDATION), "thresholds": sha_path(CUTOFFS),
            "per_presentation_per_method": 8, "presentations": sorted(buckets),
            "comparisons": len(entries), "tiers": len(cfg["tiers"]), "identical": True,
            "evidence_sha256": sha(canonical(entries)), "release": False}
    print("offline adapter", save(PROBE, info))


if __name__ == "__main__":
    run()
