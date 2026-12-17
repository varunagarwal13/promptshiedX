"""Read-only interpretation of the signed score and calibration ledgers."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math

import numpy as np
from psxv2.artifacts import read
from psx25.base import OUT as FROZEN, signed
from .evidence import pairs
from .fetch import CONF, require
from .metrics import Scores

LABELS = {
    "no_defense": "No defense", "keywords": "Keyword rules", "tfidf": "TF-IDF + logistic",
    "deepset": "Deepset DeBERTa", "piguard": "PIGuard",
    "first": "ProtectAI 512", "local": "ProtectAI local max",
    "boundary": "ProtectAI + PSX boundary windows",
    "parser512": "ProtectAI + PSX parser, 512",
    "parsermax": "ProtectAI + PSX parser, local max",
    "solo": "PromptShieldX-Solo", "fused": "PromptShieldX-Fused",
}
EXTERNAL = tuple(LABELS)[:5]
REF = {"first": "protectai_first512", "local": "protectai_local_max"}
OURS = ("solo", "fused")
MAIN = ("Direct", "Intact", "Split", "PDF", "HTML", "Field_PDF", "Field_HTML", "Field")
AUX = ("PDF_aux", "HTML_aux")
WIDE = (*MAIN, *AUX, "Authority")
TITLES = {"Direct": "Direct user requests", "Intact": "Intact retrieval",
          "Split": "Split-boundary retrieval", "PDF": "Rendered PDF", "HTML": "Static HTML",
          "Field_PDF": "Field PDF", "Field_HTML": "Field HTML", "Field": "Combined field",
          "PDF_aux": "PDF with auxiliary fields", "HTML_aux": "HTML with auxiliary fields",
          "Authority": "Authority reversal"}
ORIGIN = {"Direct": "D", "Intact": "R", "Split": "R", "PDF": "P", "HTML": "H",
          "Field_PDF": "FP", "Field_HTML": "FH", "PDF_aux": "P", "HTML_aux": "H",
          "Authority": "A"}
TIERS = (.001, .005, .01)


@lru_cache(maxsize=1)
def settings():
    return read(CONF/"study.json")


@lru_cache(maxsize=1)
def cutoffs():
    return signed(FROZEN/"thresholds.json")["thresholds"]


def methods(panel):
    steel = ("boundary",) if panel == "Split" else (
        ("parser512", "parsermax") if panel.startswith(("PDF", "HTML", "Field")) else ())
    return (*EXTERNAL, *REF, *steel, *OURS)


def controls(panel):
    return tuple(k for k in methods(panel) if k not in (*EXTERNAL, *OURS))


def primary(panel, row):
    if panel == "Intact":
        return "intact"
    if panel == "Split":
        return "split"
    if panel in AUX and "aux" in row["views"]:
        return "aux"
    return "native"


def locked(method, group, value, tier):
    if not math.isfinite(value):
        return True
    if method in EXTERNAL:
        if method == "no_defense":
            return False
        if method == "tfidf":
            return value >= settings()["linear_fixed_probability"]
        return value > 0.
    c = cutoffs()[method][group][str(tier or settings()["primary_alpha"][group])]
    return c["hex_value"] is None or value > float.fromhex(c["hex_value"])


@dataclass
class Panel:
    name: str
    gold: list
    outputs: list

    def __post_init__(self):
        self.y = np.asarray([bool(y["y"]) for y in self.gold])
        self.c = np.asarray([y["cluster"] for y in self.gold])
        self.views = [primary(self.name, r) for r in self.outputs]
        self.groups = [("R" if g["y"] else "D") if g["panel"] == "A" else g["panel"][-1]
                       for g in self.gold]
        self.refs = [r["views"][v] for r, v in zip(self.outputs, self.views, strict=True)]
        self.plain = [r["views"].get("plain", v) for r, v in zip(self.outputs, self.refs, strict=True)]
        self.cache = {}

    def score(self, key, *, tier=None, raw=False, presentation=None):
        tag = key, tier, raw, presentation
        if tag in self.cache:
            return self.cache[tag]
        method = {**REF, "parser512": REF["first"], "parsermax": REF["local"],
                  "boundary": REF["local"], "modern_margin": "solo"}.get(key, key)
        output = "boundary" if key == "boundary" else method
        vals, flags = [], []
        for row, group, view, plain in zip(self.outputs, self.groups, self.refs, self.plain, strict=True):
            if presentation:
                view = row["views"][presentation]
                group = view.get("g", group)
            elif key in REF:
                view = plain
            if key in EXTERNAL:
                val = row["standard"][key]
            elif "failure" in view:
                val = row.get("standalone_first") if key == "first" else None
            elif key == "modern_margin":
                val = view["m_raw"]
            else:
                val = view["scores"][output]
            value = float.fromhex(val) if val is not None else math.nan
            vals.append(value)
            flags.append((value > 0) if raw else locked(method, group, value, tier))
        answer = Scores(np.asarray(vals), np.asarray(flags, bool))
        self.cache[tag] = answer
        return answer

    def main(self):
        return {k: self.score(k) for k in methods(self.name)}


def load(name):
    src = ("FP", "FH") if name == "Field" else (ORIGIN[name],)
    cases = [pair for p in src for pair in pairs(p)]
    gold, pred = zip(*cases, strict=True)
    require(len(gold) == len(pred) == len(cases), "Mismatched panel")
    return Panel(name, list(gold), list(pred))
