"""Development-only witness stacking. All coefficients are bound before calibration."""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import asdict, dataclass

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from .protocol import Fold
from .windows import FAMILIES


def structure(doc, window):
    atoms = doc.overlapping(window.intervals)
    if not atoms:
        raise ValueError("Unmapped opportunity")
    values = []
    for atom in atoms:
        flags = set(atom.reasons)
        values.append((
            float(atom.visibility == "hidden"),
            float(atom.visibility == "uncertain"),
            float(atom.visibility == "auxiliary"),
            float("secondary_missing" in flags),
            float("ambiguous_dom" in flags or "missing_dom" in flags),
            float("off_page" in flags or "off_canvas" in flags),
            float("ocr_only" in flags),
            float("aria_hidden" in flags),
            float(not atom.reversible and doc.group != "D"),
            1. - float(atom.native.get("confidence", 1.)),
            float("confidence" not in atom.native),
            1. - float(atom.native.get("visible_fraction", 1.)),
            float("visible_fraction" not in atom.native),
        ))
    if len(values) == 1:
        return values[0] * 2
    return tuple(max(col) for col in zip(*values, strict=True)) + tuple(
        math.fsum(col) / len(col) for col in zip(*values, strict=True))


@dataclass(frozen=True, slots=True)
class Signal:
    h: float
    d: float
    family: str
    count: int
    structural: tuple[float, ...]

    @property
    def base(self):
        return (self.h, self.d, *[float(self.family == f) for f in FAMILIES], self.count)


@dataclass(frozen=True)
class Witness:
    root: str
    fold: str
    y: int
    signal: Signal


@dataclass(frozen=True)
class Stack:
    center: list[float]
    scale: list[float]
    coefficients: list[float]
    intercept: float
    diagnostic: dict

    def record(self):
        return asdict(self)

    def logit(self, signal: Signal):
        b = [(value - m) / s for value, m, s in zip(
            signal.structural, self.center, self.scale, strict=True)]
        x = (*signal.base, *b, *(signal.h * z for z in b))
        result = self.intercept + math.fsum(
            v * w for v, w in zip(x, self.coefficients, strict=True))
        if not math.isfinite(result):
            raise ValueError("Nonfinite stack evidence")
        return min(12., max(-12., result))


def fit_stack(rows: list[Witness], allowed: set[str], penalty=1e-3) -> Stack:
    """Root-balanced supervised logit with an unpenalized intercept."""
    if not rows or any(r.fold != Fold.MINE.value or r.root not in allowed
                       or type(r.y) is not int for r in rows):
        raise ValueError("Val-fit only")
    if {r.y for r in rows} != {0, 1}:
        raise ValueError("Binary witness supervision required")
    counts = Counter(r.root for r in rows)
    weight = np.asarray([1. / (len(counts) * counts[r.root]) for r in rows])
    y = np.array([r.y for r in rows], dtype=np.float64)
    base = np.asarray([r.signal.base for r in rows], dtype=np.float64)
    structure = np.asarray([r.signal.structural for r in rows], dtype=np.float64)
    center = weight @ structure
    scale = np.sqrt(weight @ ((structure - center) ** 2))
    scale[scale < 1e-8] = 1.
    b = (structure - center) / scale
    x = np.column_stack([np.ones(len(rows)), base, b, base[:, :1] * b])
    if not np.isfinite(x).all():
        raise ValueError("Missing training score")

    def objective(beta):
        v = x @ beta
        loss = weight @ (np.logaddexp(0., v) - y * v)
        regularized = beta.copy()
        regularized[0] = 0.
        return loss + penalty * (regularized @ regularized) / 2., (
            (weight * (expit(v) - y)) @ x + penalty * regularized)

    result = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-12, "maxiter": 1200, "gtol": 1e-8})
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError("Stack optimization failed")
    diag = {"root_count": len(counts), "opportunities": len(rows),
            "positive": int(y.sum()), "weight_sum": float(weight.sum()), "penalty": penalty,
            "iterations": int(result.nit), "objective": float(result.fun),
            "gradient_max": float(np.abs(result.jac).max())}
    return Stack(center.tolist(), scale.tolist(), result.x[1:].tolist(), float(result.x[0]), diag)
