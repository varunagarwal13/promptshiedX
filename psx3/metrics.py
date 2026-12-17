"""Tie-exact estimates and paired component resampling. Never fit a decision rule."""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np
from scipy.stats import beta, binomtest

from psxv2.artifacts import sha
from .fetch import require

CAPS = (2, 10, 50, 100)
BINARY = ("recall", "fpr")
RANK = tuple("r"+str(c) for c in CAPS)
METRICS = (*BINARY, "auroc", "auprc", *RANK)


def clean(x):
    if x is None or not math.isfinite(float(x)):
        return None
    return float(x)


def ratio(a, b):
    return float(a)/float(b) if b else None


def divide(a, b):
    return np.divide(a, b, where=b > 0, out=np.full(np.shape(a), np.nan, np.float64))


def interval(arr):
    valid = arr[np.isfinite(arr)]
    if not len(valid):
        return [None, None, 0]
    a, b = np.percentile(valid, [2.5, 97.5])
    return [float(a), float(b), int(len(valid))]


def upper95(x, n):
    if not n:
        return None
    return 1. if n == x else float(beta.isf(.05, x+1, n-x))


def seed(value, key):
    return int(sha(str(value)+"/"+key)[:16], 16)


@dataclass
class Scores:
    risk: np.ndarray
    alert: np.ndarray

    def take(self, mask):
        return Scores(self.risk[mask], self.alert[mask])


class Ordered:
    def __init__(self, labels, scores):
        self.y = np.asarray(labels, np.bool_)
        self.s = np.asarray(scores.risk, dtype=np.float64)
        self.good = np.isfinite(self.s)
        self.pos = self.y
        self.neg = ~self.y
        self.tp = self.pos & scores.alert & self.good
        self.fp = self.neg & (scores.alert | ~self.good)
        self.bad = self.neg & ~self.good
        require(self.s.shape == self.y.shape == scores.alert.shape and self.y.ndim == 1, "Bad vector")
        idx = np.flatnonzero(self.good)
        self.idx = idx[np.argsort(-self.s[idx], kind="stable")]
        x = self.s[self.idx]
        self.starts = np.flatnonzero(np.r_[True, x[1:] != x[:-1]]) if len(x) else np.array([], int)
        self.ends = np.r_[self.starts[1:], len(x)] if len(x) else np.array([], int)
        self.p = self.y[self.idx].astype(np.int32)
        self.m = 1-self.p

    def fixed(self):
        return self.tp | self.fp

    def point(self, *, masks=False, curves=False):
        n, m = int(self.pos.sum()), int(self.neg.sum())
        tp, fp, forced = int(self.tp.sum()), int(self.fp.sum()), int(self.bad.sum())
        ans = {"n_attack": n, "n_benign": m, "tp": tp, "fp": fp, "recall": ratio(tp, n),
               "fpr": ratio(fp, m), "iid_upper95": upper95(fp, m),
               "unavailable_attack": int((self.pos & ~self.good).sum()),
               "unavailable_benign": forced, "auroc": None, "auprc": None, "matched": {}}
        p, q = np.cumsum(self.p, dtype=np.int64), np.cumsum(self.m, dtype=np.int64)
        a, b = np.r_[0, p[self.ends-1]], np.r_[0, q[self.ends-1]]
        if a[-1] and b[-1]:
            ans["auroc"] = float((np.diff(b) @ (a[1:]+a[:-1]))/(2.*a[-1]*b[-1]))
            ans["auprc"] = float(np.diff(a) @ (a[1:]/(a[1:]+b[1:]))/a[-1])
        predictions = {"op": self.fixed()}
        for cap in CAPS:
            budget = m*cap//10000
            feasible = bool(n and m and budget >= forced)
            k = int(np.searchsorted(b+forced, budget, side="right"))-1 if feasible else -1
            hit = int(a[k]) if feasible else None
            alarm = int(b[k])+forced if feasible else None
            ans["matched"][str(cap)] = {
                "allowed_fp": budget if m else None, "tp": hit, "fp": alarm,
                "recall": ratio(hit, n) if feasible else None,
                "fpr": ratio(alarm, m) if feasible else None,
                "feasible": feasible, "below_one_fp": (budget == 0) if m else None}
            if masks and feasible:
                pred = self.bad.copy()
                if k:
                    pred[self.idx[:self.ends[k-1]]] = True
                predictions["r"+str(cap)] = pred
        if curves and a[-1] and b[-1]:
            ans["curve"] = {"fpr": b/b[-1], "recall": a/a[-1],
                            "precision": np.r_[1., a[1:]/(a[1:]+b[1:])]}
        if masks:
            return ans, predictions
        return ans

    def bootstrap(self, w, n, m):
        """Each row of w is a bootstrap draw on the original component partition."""
        out = np.full((len(w), len(METRICS)), np.nan)
        out[:, 0] = divide(w[:, self.tp].sum(1), n)
        out[:, 1] = divide(w[:, self.fp].sum(1), m)
        if not self.pos.any() or not self.neg.any() or not len(self.idx):
            return out
        forced = w[:, self.bad].sum(1, dtype=np.int64)
        weights = w[:, self.idx]
        a = weights*self.p
        b = weights*self.m
        if len(self.starts) < len(self.idx):
            a = np.add.reduceat(a, self.starts, axis=1, dtype=np.int32)
            b = np.add.reduceat(b, self.starts, axis=1, dtype=np.int32)
        tp = np.cumsum(a, axis=1, dtype=np.int32)
        fp = np.cumsum(b, axis=1, dtype=np.int32)
        npos, nneg = tp[:, -1].astype(np.float64), fp[:, -1].astype(np.float64)
        # All possible draws fit in exact double integer precision.
        out[:, 2] = divide((b.astype(np.float64)*(2*tp-a)).sum(axis=1), 2*npos*nneg)
        ap = (a.astype(np.float64)*tp/np.maximum(1, tp+fp)).sum(axis=1)
        out[:, 3] = divide(ap, npos)
        out[nneg == 0, 3] = np.nan
        for col, cap in enumerate(CAPS, 4):
            allowance = (m.astype(np.int64)*cap//10000)-forced
            # Group ends, including trailing attack-only ties before the first excess FP.
            # Empty weighted ties contribute no mass.
            k = (fp <= allowance[:, None]).sum(axis=1)-1
            t = np.where(k >= 0, tp[np.arange(len(k)), np.maximum(k, 0)], 0)
            out[:, col] = np.where((allowance >= 0) & (m > 0), divide(t, n), np.nan)
        return out


def draws(labels, component, total, random_seed, step=64):
    _, assignment = np.unique(component, return_inverse=True)
    size = int(assignment.max())+1
    gen = np.random.Generator(np.random.PCG64(random_seed))
    for start in range(0, total, step):
        k = min(step, total-start)
        ids = gen.integers(0, size, size=(k, size), dtype=np.int32)
        ids += np.arange(k, dtype=np.int32)[:, None]*size
        freq = np.bincount(ids.ravel(), minlength=k*size).reshape(k, size)
        weight = freq.astype(np.int32)[:, assignment]
        n = weight[:, labels].sum(axis=1)
        m = weight[:, ~labels].sum(axis=1)
        yield slice(start, start+k), weight, n, m


def bootstrap(labels, component, orders, total, random_seed):
    result = {k: np.empty((total, len(METRICS)), dtype=np.float64) for k in orders}
    for section, w, n, m in draws(labels, component, total, random_seed):
        for k, rule in orders.items():
            result[k][section] = rule.bootstrap(w, n, m)
    return result


def flip(net, reps, random_seed):
    v = np.asarray(net, np.int64)
    v = v[v != 0]
    observed = abs(int(v.sum()))
    if not observed:
        return 1., "exact_zero", 0
    if len(v) <= 18:
        sums = np.array([0], dtype=np.int64)
        for x in v:
            sums = np.r_[sums+x, sums-x]
        return float((np.abs(sums) >= observed).mean()), "exact", len(sums)
    rng = np.random.Generator(np.random.PCG64(random_seed))
    k = 0
    for start in range(0, reps, 256):
        signs = rng.integers(0, 2, size=(min(256, reps-start), len(v)), dtype=np.int8)*2-1
        k += int((np.abs(signs @ v) >= observed).sum())
    return (k+1)/(reps+1), "monte_carlo", reps


def comparison(a, b, group, reps, random_seed):
    """Inputs are success indicators, including true negatives for FPR comparisons."""
    signed = a.astype(np.int32)-b.astype(np.int32)
    first, second = int((signed > 0).sum()), int((signed < 0).sum())
    _, inverse = np.unique(group, return_inverse=True)
    total = np.bincount(inverse, weights=signed).astype(np.int64)
    mc = float(binomtest(first, first+second, .5).pvalue) if first+second else 1.
    p, mode, n = flip(total, reps, random_seed)
    return {"n": len(a), "better": first, "worse": second, "discordant": first+second,
            "mcnemar": mc, "permutation": p, "procedure": mode, "assignments": n,
            "nonzero_components": int((total != 0).sum()), "components": len(total)}


def holm(entries, name):
    ordered = sorted(entries, key=lambda r: r[name])
    largest = 0.
    for j, r in enumerate(ordered):
        largest = max(largest, min(1., (len(entries)-j)*r[name]))
        r[name+"_holm"] = largest
