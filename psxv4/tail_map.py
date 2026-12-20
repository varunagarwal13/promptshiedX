"""Fit prespecified tail-aware ranking maps from signed Mining observations."""
from collections import Counter, defaultdict
import math

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp
from threadpoolctl import threadpool_limits

from psx25.base import get_rows, signed
from psx25.fit import FIT_MAPS
from psx25.fusion import predict, recipe
from psx25.generate import aligned
from psxv2.analysis import cohorts
from psxv2.metrics import roc_at
from psxv2.observations import REFERENCE, number

from .ablation import CAPS, features
from .coverage import write_record

VARIANTS = ("tail", "tail_peak", "anchored", "anchored_peak")


def weighted_loss(beta, x, y, w, anchor, strength):
    z = x @ beta
    losses = np.logaddexp(0., (1 - 2*y)*z)
    clean = y == 0
    tilt = np.log(w[clean]) + losses[clean]/.45
    log_mgf = logsumexp(tilt)
    mass = w.copy()
    mass[clean] = .60*w[clean] + .20*np.exp(tilt-log_mgf)
    d = beta - anchor
    value = w @ losses + .40*(.45*.5*log_mgf - w[clean] @ losses[clean])
    return value + .5*strength*(d @ d), x.T @ (mass*(expit(z)-y)) + strength*d


def fit(rows, prior, anchor_enabled):
    roots = Counter(root for root, _, _ in rows)
    classes = Counter({y: len({root for root, label, _ in rows if label == y}) for y in (0, 1)})
    names = sorted(rows[0][2])
    x = np.array([[value[k] for k in names] for _, _, value in rows])
    y = np.array([label for _, label, _ in rows])
    w = np.array([.5/(roots[root]*classes[label]) for root, label, _ in rows])
    keep = np.ptp(x, axis=0) > 1e-12
    used = [name for name, enable in zip(names, keep, strict=True) if enable]
    center, scale = x[:, keep].mean(0), x[:, keep].std(0)
    x = np.column_stack([np.ones(len(x)), (x[:, keep]-center)/scale])
    original = np.array([prior["weights"].get(k, 0.) for k in used])
    anchor = (np.r_[prior["intercept"] + center @ original, original*scale]
              if anchor_enabled else np.zeros(x.shape[1]))
    with threadpool_limits(limits=1):
        result = minimize(weighted_loss, anchor, args=(x, y, w, anchor, .15 if anchor_enabled else .015),
                          jac=True, method="L-BFGS-B", options={"maxiter": 1500, "gtol": 1e-9})
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError(result.message)
    active = result.x[1:] / scale
    return {"coef": dict(zip(used, active.tolist(), strict=True)),
            "offset": float(result.x[0] - center @ active), "rows": len(x), "roots": len(roots),
            "dropped":[name for name, enable in zip(names, keep, strict=True) if not enable],
            "objective": float(result.fun)}


def score(model, evidence):
    return model["offset"] + math.fsum(model["coef"][k]*evidence[k] for k in sorted(model["coef"]))


def coordinates(view, spec, method, variant):
    return features(view, spec, method, "peak_length" if variant.endswith("peak") else "learned")


def run():
    spec = recipe()
    maps = signed(FIT_MAPS)["maps"]
    experiments = [(variant, method) for variant in VARIANTS for method in ("solo", "fused")]
    train = defaultdict(list)
    for row, item in aligned(get_rows("fusion"), "fusion"):
        if not item["failure"]:
            for view in item["views"]:
                for var, method in experiments:
                    train[var, method, spec["routes"][row["g"]]].append(
                        (row["root"], row["y"], coordinates(view, spec, method, var)))
    candidates = {"/".join(k): fit(rows, maps[k[1]][k[2]], k[0].startswith("anchored"))
                  for k, rows in train.items()}
    records = []
    for row, item in aligned(get_rows("report"), "report"):
        group = row["g"]
        route = spec["routes"][group]
        if item["failure"]:
            values = dict.fromkeys(("archive", *REFERENCE, *("/".join(k) for k in experiments)), math.inf)
            length = 0
        else:
            view = item["views"][0]
            length = view["tokens"]
            values = {k: number(view["scores"][k]) for k in REFERENCE}
            values["archive"] = predict(view, group, maps, spec, "fused")
            for var, method in experiments:
                values[f"{var}/{method}"] = score(candidates[f"{var}/{method}/{route}"],
                                                coordinates(view, spec, method, var))
        records.append((row, {"case": item["case"], "length": length, "values": values}))
    results = {}
    for name, panel in cohorts(records).items():
        clean = [o for r, o in panel if not r["y"]]
        attack = [o for r, o in panel if r["y"]]
        if not clean or not attack:
            continue
        limit = int(np.quantile([o["length"] for o in clean], .75, method="higher"))
        results[name] = {"long_n": sum(o["length"] >= limit for o in clean), "matched": {}}
        for key in clean[0]["values"]:
            neg = [o["values"][key] for o in clean]
            points = []
            for cap in CAPS:
                p = roc_at(neg, [o["values"][key] for o in attack], cap)
                cutoff = sorted(neg, reverse=True)[p["budget"]]
                p["long_fp"] = sum(o["length"] >= limit and o["values"][key] > cutoff for o in clean)
                points.append(p)
            results[name]["matched"][key] = points
    gate = {}
    for var in VARIANTS:
        direct, split = (results[g]["matched"][f"{var}/fused"] for g in ("direct","boundary"))
        ref_d, ref_s = (results[g]["matched"]["archive"] for g in ("direct","boundary"))
        diffs = [b["tp"] - a["tp"] for a, b in zip(ref_d + ref_s, direct + split, strict=True)]
        long = [b["long_fp"] - a["long_fp"] for a, b in zip(ref_s, split, strict=True)]
        gate[var] = {"tp_deltas_direct_then_split": diffs, "split_long_fp_deltas": long,
                     "pass": min(diffs)>=0 and max(diffs)>0 and max(long)<=0}
    write_record("round2_tail.json", {"models": candidates, "panels": results, "gate": gate})


if __name__ == "__main__":
    run()
