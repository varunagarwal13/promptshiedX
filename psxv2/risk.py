"""Conservative order-statistic calibration for frozen benign root maxima."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np
from scipy.stats import beta, binom, hypergeom

from .protocol import Fold, GROUPS


def upper(errors: int, n: int, delta: float) -> float:
    """One-sided exact binomial upper limit on a fixed, independent decision."""
    if not 0 <= errors <= n or n <= 0 or not 0 < delta < 1:
        raise ValueError("Invalid binomial parameters")
    return 1.0 if errors == n else float(beta.isf(delta, errors + 1, n - errors))


def rank_budget(n: int, alpha: float, epsilon: float, *, remainder: int | None = None) -> int:
    """Largest k with violation probability <= epsilon. -1 means infeasible.

    Optional finite-frame mode concerns a uniform split without replacement.
    It never justifies the population interpretation for convenience samples.
    """
    if n < 0 or not (0 < alpha < 1 and 0 < epsilon < 1):
        raise ValueError("Invalid rank budget")
    if remainder is not None and remainder < 1:
        raise ValueError("Empty sealed remainder")
    lo, hi = -1, n
    while lo + 1 < hi:
        k = (lo + hi) // 2
        if remainder is None:
            prob = binom.cdf(k, n, alpha)
        else:
            marked = math.floor(alpha * remainder) + k + 1
            prob = hypergeom.cdf(k, n + remainder, marked, n)
        if prob <= epsilon:
            lo = k
        else:
            hi = k
    return lo


@dataclass(frozen=True)
class Threshold:
    channel: str
    alpha: float
    delta: float
    n: int
    k: int
    rank: int | None
    hex_value: str | None
    upper_at_k: float | None
    observed_above: int | None
    tied: int
    forced: int
    model_sha256: str
    fold_sha256: str
    status: str

    def record(self):
        return asdict(self)

    def alerts(self, score: float) -> bool:
        # A missing threshold is REVIEW, never an implicit ALLOW.
        if self.hex_value is None or not math.isfinite(score):
            return True
        return score > float.fromhex(self.hex_value)


@dataclass(frozen=True)
class RootScore:
    root: str
    group: str
    fold: str
    label: int
    views: tuple[float, ...]

    def worst(self) -> float:
        if self.fold != Fold.CAL.value or self.label != 0 or self.group not in GROUPS:
            raise ValueError("Only benign locked calibration roots may be used")
        if not self.root or not self.views:
            raise ValueError("Empty root or layout set")
        return max(v if math.isfinite(v) else math.inf for v in self.views)


def fit(roots, group, model_hash, fold_hash, *, alphas=(.001, .005, .01), cells=120,
        family_delta=.05, forbidden_roots=frozenset()):
    if group not in GROUPS or cells < len(GROUPS) * len(alphas) or cells <= 0:
        raise ValueError("Unbudgeted cells")
    if not model_hash or not fold_hash:
        raise ValueError("Unbound calibration")
    seen = set()
    maxima = []
    for sample in roots:
        if (sample.group != group or sample.root in forbidden_roots
                or sample.root in seen):
            raise ValueError("Duplicate, leaked or misrouted root")
        seen.add(sample.root)
        maxima.append(sample.worst())
    maxima.sort()
    eps = family_delta / cells
    n = len(seen)
    forced = sum(not math.isfinite(v) for v in maxima)
    result = {}
    for alpha in alphas:
        k = rank_budget(n, alpha, eps)
        rank = n - k if k >= 0 else None
        value = maxima[rank - 1] if rank else None
        eligible = value is not None and math.isfinite(value)
        t = Threshold(
            group, alpha, eps, n, k, rank,
            float(value).hex() if eligible else None,
            upper(k, n, eps) if k >= 0 else None,
            sum(z > value for z in maxima) if eligible else None,
            maxima.count(value) if eligible else 0,
            forced, model_hash, fold_hash,
            "engineering_iid_assumption_only" if eligible else
            ("insufficient_roots" if rank is None else "too_many_failures"))
        result[alpha] = t
    return result


def length_adjusted(logits, tau=1.0):
    """Numerically stable log-mean-exp, preserving nonfinite failures."""
    values = list(logits)
    if not values or not all(map(math.isfinite, values)):
        return math.inf
    if tau <= 0 or not math.isfinite(tau):
        raise ValueError("Temperature must be positive")
    largest = max(values)
    return largest + tau * math.log(math.fsum(math.exp((v - largest) / tau)
                                              for v in values) / len(values))


def aggregate(families, mode="normalized"):
    """Inputs map family to unique evidence tuples and logits.

    Invalid or missing mandatory evidence fails closed. The maximum and
    local-only ablations are calibrated separately on the same roots.
    """
    if mode not in {"normalized", "local", "max"}:
        raise ValueError("Unknown pooling mode")
    if not families.get("local"):
        return math.inf
    pooled = []
    for family, evidence in families.items():
        if not evidence or (mode == "local" and family != "local"):
            continue
        if not all(map(math.isfinite, evidence.values())):
            return math.inf
        if mode == "max":
            pooled.append(max(evidence.values()))
        else:
            pooled.append(length_adjusted(evidence.values()))
    return max(pooled)


def iid_max_fpr(p: float, opportunities: int):
    if not 0 <= p <= 1 or opportunities < 1:
        raise ValueError("Invalid false alarm probability or length")
    if p == 1:
        return 1.
    return -math.expm1(opportunities * math.log1p(-p))
