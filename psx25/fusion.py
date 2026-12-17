"""Positive-coefficient, class- and root-balanced conditional scorers."""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp
from threadpoolctl import threadpool_limits

from psxv2.observations import REFERENCE, exact, number
from psxv2.risk import length_adjusted

from .base import CFG, check, read
from .surfaces import NAMES

SPEC = CFG / "fusion.json"
M = ("m_main", "m_order", "m_scope")
P = ("p_native", "p_local", "p_scope")
IR = ("hidden", "discrepancy")
JOINT = ("gain", "signed_delta")
PARAMS = {
    "solo": (*M, *JOINT, *IR, *NAMES),
    "fused": (*M, *JOINT, *P, "union", *IR, *NAMES),
    "solo_core": (*M[:2], *JOINT, *IR),
    "fused_core": (*M[:2], *JOINT, *P[:2], *IR),
    "specialist_routed": (*P, *IR, *NAMES),
    "fused_no_delta": (*M, *P, "union", *IR, *NAMES),
}
LOCAL_ONLY = {"fused_local": "fused", "solo_local": "solo"}
METHODS = (*PARAMS, *LOCAL_ONLY, *REFERENCE)
TARGETS = ("fused", "solo", *REFERENCE)
ROUTES = ("direct", "indirect")


def recipe():
    spec = read(SPEC)
    check(set(spec["prior"]) == set(PARAMS["fused"]) and spec["coefficient_floor"] > 0
          and 0 <= spec["tail_weight"] < 1 and spec["tail_temperature"] > 0
          and spec["regularization"] > 0 and spec["modern_scale"] > 0
          and spec["specialist_scale"] > 0 and spec["routes"] ==
          {"D": "direct", "R": "indirect", "P": "indirect", "H": "indirect"},
          "Incomplete fusion recipe")
    return spec


def anchor(spec, mode):
    out = {}
    names = PARAMS[mode]
    for name in names:
        w = spec["prior"][name]
        if name in M and not set(names).intersection(P):
            w *= spec["single_modern_multiplier"]
        if name in P and not set(names).intersection(M):
            w *= spec["single_specialist_multiplier"]
        out[name] = w
    return out


def support(raw, first, second):
    a = [first, second]
    if raw["lme"] is not None:
        a.append(number(raw["lme"]))
    return length_adjusted(a)


def coordinates(view, spec, *, local=False, mode="fused"):
    """Monotone in the logged risk coordinates for a fixed route and layout.

    Solo never reads either ProtectAI field. Local has no cross-cut model or
    lexical input. A first-512 score is replaced by local max if there is a cut.
    """
    wanted = PARAMS[mode]
    choice = "within" if local else "full"
    modern = view["modern"]
    x = {name: number(modern[name]) for name in IR}
    if "gain" in wanted:
        x["gain"] = 0. if local else number(modern["gain"])
        # Keep a strictly increasing path even when no boundary improves on an isolate.
        pairs = () if local else modern["pairs"]
        x["signed_delta"] = (math.fsum(math.asinh(number(d)/4) for _, d in pairs)/len(pairs)
                             if pairs else 0.)
    if set(NAMES).intersection(wanted):
        x.update(zip(NAMES, modern[choice]["flags"], strict=True))
    if M[0] in wanted:
        main = number(modern["local" if local else "main"])
        order = number(modern["local" if local else "aligned"])
        x["m_main"] = math.asinh(main/spec["modern_scale"])
        x["m_order"] = math.asinh(order/spec["modern_scale"])
        if M[2] in wanted:
            z = support(modern[choice], main, order)
            x["m_scope"] = math.asinh(z/spec["modern_scale"])
    if P[0] in wanted:
        loc = number(view["scores"][REFERENCE[1]])
        native = loc if local and view["cuts"] else number(view["scores"][REFERENCE[0]])
        x["p_native"] = math.asinh(native/spec["specialist_scale"])
        x["p_local"] = math.asinh(loc/spec["specialist_scale"])
        if P[2] in wanted:
            z = support(view["specialist"][choice], native, loc)
            x["p_scope"] = math.asinh(z/spec["specialist_scale"])
    if "union" in wanted:
        x["union"] = max(x["m_scope"], x["p_scope"])
    check(set(x) == set(wanted) and all(math.isfinite(v) for v in x.values()),
          "Invalid risk coordinate")
    return x


def logit(model, x):
    keys = model["names"]
    check(set(model["weights"]) == set(keys) == set(x)
          and all(model["weights"][name] > 0 for name in keys),
          "Missing coordinate or nonmonotone coefficient")
    val = model["intercept"] + math.fsum(x[name] * model["weights"][name] for name in keys)
    check(math.isfinite(val), "Nonfinite score")
    return val


def predict(view, group, maps, spec, method):
    if method in REFERENCE:
        return number(view["scores"][method])
    mode = LOCAL_ONLY.get(method, method)
    params = maps[mode][spec["routes"][group]]
    check(params["names"] == list(PARAMS[mode]), "Changed feature order")
    return logit(params, coordinates(view, spec, local=method in LOCAL_ONLY, mode=mode))


def scores(sample, maps, spec):
    """No labels or annotations. One vector of hex margins per admitted layout."""
    views = []
    for v in sample["views"]:
        if sample["failure"]:
            check(all(v["scores"][r] == "inf" for r in REFERENCE), "Inconsistent failure")
            values = dict.fromkeys(METHODS, "inf")
        else:
            values = {k: exact(predict(v, sample["g"], maps, spec, k)) for k in METHODS}
        views.append({"scores": values, "cuts": v.get("cuts"), "local_sha256": v.get("local_sha256"),
                      "tokens": v.get("tokens")})
    return {**sample, "views": views}


@dataclass(frozen=True, slots=True)
class TrainingRow:
    root: str
    row: str
    fold: str
    label: int
    route: str
    values: dict[str, float]
    component: str


def objective(beta, design, label, mass, base, spec):
    """Balanced logistic risk plus entropic upper-tail emphasis on benign losses."""
    s = design @ beta
    clean = label == 0
    loss = np.logaddexp(0., (1.-2.*label)*s)
    radius = spec["tail_weight"]
    temp = spec["tail_temperature"]
    logits = np.log(mass[clean]) + loss[clean]/temp
    total = logsumexp(logits)
    weights = mass.copy()
    weights[clean] = (1.-radius)*mass[clean] + radius*np.exp(logits-total)
    deviation = beta[1:] - base
    scale = spec["regularization"]
    value = .5*(mass @ loss + radius*(temp*total-mass[clean] @ loss[clean])
                + scale*(deviation @ deviation))
    grad = .5*(weights * (expit(s) - label)) @ design
    grad[1:] += scale*deviation
    return float(value), grad


def weights_by_root(rows):
    """Give each class mass one and divide its root weights across all layouts."""
    labels = {}
    for r in rows:
        check(type(r.label) is int and r.label in (0, 1)
              and labels.setdefault(r.root, r.label) == r.label, "Inconsistent root")
    sizes = Counter(r.root for r in rows)
    counts = Counter(labels.values())
    check(set(counts) == {0, 1}, "Both labels required")
    mass = np.array([1./(counts[r.label]*sizes[r.root]) for r in rows], dtype=np.float64)
    return mass, {str(k): v for k, v in counts.items()}


def fit_model(rows, allowed, spec, mode, route):
    """Caller supplies the full signed Mining membership, including ancestry and route."""
    if not rows or route not in ROUTES or any(
        r.fold != "val_fit" or r.route != route or not r.component
        or allowed.get(r.row) != (r.root, r.label, route, r.component) for r in rows
    ):
        raise PermissionError("Fit accepts signed Mining membership only")
    mass, counts = weights_by_root(rows)
    label = np.array([r.label for r in rows], dtype=np.float64)
    names = PARAMS[mode]
    design = np.asarray([[1., *(r.values[k] for k in names)] for r in rows], dtype=np.float64)
    check(np.isfinite(design).all(), "Nonfinite fit")
    prior = anchor(spec, mode)
    base = np.array([prior[name] for name in names], dtype=np.float64)
    floor = spec["coefficient_floor"]
    with threadpool_limits(limits=1):
        opt = minimize(objective, np.r_[0., base], args=(design, label, mass, base, spec),
                       jac=True, method="L-BFGS-B", options=spec["optimizer"],
                       bounds=[(None, None)] + [(floor, None)]*len(names))
    jac = opt.jac.copy()
    jac[1:] = np.where((opt.x[1:] <= floor + 1e-10) & (jac[1:] > 0), 0., jac[1:])
    err = float(np.max(np.abs(jac)))
    check(opt.success and np.isfinite(opt.x).all() and min(opt.x[1:]) >= floor
          and err <= spec["optimizer_check"], "Nonconverged positive logistic fit")
    return {"names": list(names), "weights": dict(zip(names, opt.x[1:].tolist(), strict=True)),
            "intercept": float(opt.x[0]), "layout_rows": len(rows), "roots": counts,
            "objective": float(opt.fun), "projected_gradient": err, "iterations": int(opt.nit),
            "constant_features": [k for j, k in enumerate(names)
                                  if np.ptp(design[:, j+1]) == 0.],
            "positive_floor": floor}
