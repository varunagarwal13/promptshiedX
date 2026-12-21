"""Positive-slope, channel-specific stacking of the contextual encoder on Mining only."""
from __future__ import annotations

from collections import Counter
import math

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from threadpoolctl import threadpool_limits

from psx25.base import get_rows
from psxv2.artifacts import read, sha_path
from .evidence import INPUT_NAMES, load
from .span import CODE, DEV, REG, record, require

SUBSETS = {
    "teacher": (0,),
    "span": (3, 4, 5),
    "specialist": (1, 2, 3, 4, 5),
    "residual": (0, 3, 4, 5),
    "joint": (0, 1, 2, 3, 4, 5),
}
RIDGE = .015
ROUTES = ("D", "I")
MODES = ("raw", "dual", "conditional")
TRIALS = tuple(f"{subset}/{mode}" for subset in SUBSETS if subset != "teacher" for mode in MODES)
CONTROL = "teacher/dual"


def route(group):
    require(group in ("D","R","P","H"), "Untrusted route")
    return "D" if group == "D" else "I"


def fit_route(rows, indices):
    require(rows and all(row["fold"] == "val_fit" for row in rows), "Mining required")
    roots = {}
    sizes = Counter()
    design, labels, ids = [], [], []
    for row in rows:
        key, label = row["root"], row["y"]
        require(roots.setdefault(key, label) == label, "Conflicting root labels")
        for view in row["views"]:
            ids.append(key)
            sizes[key] += 1
            design.append([*view["base"], *row["span"]])
            labels.append(label)
    counts = Counter(roots.values())
    require(set(counts) == {0,1}, "Both Mining classes required")
    mass = np.asarray([.5/(sizes[key]*counts[roots[key]]) for key in ids],dtype=np.float64)
    require(abs(mass.sum()-1.) < 1e-12, "Unbalanced fit")
    y = np.asarray(labels,dtype=np.float64)
    values = np.asarray(design,dtype=np.float64)[:,indices]
    mean = mass @ values
    scale = np.sqrt(mass @ (values-mean)**2)
    require((scale > 0).all() and np.isfinite(values).all(), "Degenerate fit coordinate")
    x = np.column_stack((np.ones(len(y)), (values-mean)/scale))

    def objective(p):
        z = x @ p
        loss = mass @ np.logaddexp(0., (1.-2.*y)*z) + .5*RIDGE*(p[1:]@p[1:])
        grad = x.T @ (mass*(expit(z)-y))
        grad[1:] += RIDGE*p[1:]
        return loss, grad

    with threadpool_limits(limits=1):
        opt = minimize(objective, np.zeros(x.shape[1]), method="L-BFGS-B", jac=True,
                       bounds=[(None,None)] + [(0,None)]*len(indices),
                       options={"maxiter":1000,"ftol":1e-14,"gtol":1e-10})
    coef = opt.x[1:]/scale
    jac = opt.jac.copy()
    jac[1:] = np.where((coef==0) & (jac[1:] > 0.),0.,jac[1:])
    error = float(abs(jac).max())
    require(opt.success and np.isfinite(coef).all() and np.all(coef >= 0.) and
            error < 1e-6 and coef.max() > 0., "Invalid stacking solution")
    return {"intercept":float(opt.x[0] - mean @ coef), "indices":list(indices),
            "features":[INPUT_NAMES[i] for i in indices], "weights":coef.tolist(),
            "events":len(y), "roots":{str(k):v for k,v in counts.items()},
            "loss":float(opt.fun), "gradient":error}


def train():
    rows = load("fusion")
    expected = {r["id"]:(r["root"],r["row_sha256"],r["g"],r["y"]) for r in get_rows("fusion")}
    require({r["id"] for r in rows} == set(expected) and all(
        expected[r["id"]] == (r["root"],r["row_sha256"],r["g"],r["y"]) for r in rows
    ), "Mining assignment changed")
    maps = {}
    for g in ROUTES:
        part = [r for r in rows if route(r["g"]) == g]
        maps[g] = {name:fit_route(part,indices) for name,indices in SUBSETS.items()}
    info = {"role":"val_fit","ridge":RIDGE,"source":sha_path(DEV/"round3_fusion_proof.json"),
            "code":sha_path(CODE/"stacking.py"),"protocol":sha_path(REG),
            "trials":list(TRIALS), "control":CONTROL, "maps":maps}
    print("Mining stack",record("round3_maps.json",info),flush=True)


def parameters():
    source = read(DEV/"round3_maps.json")
    require(source["source"] == sha_path(DEV/"round3_fusion_proof.json")
            and source["code"] == sha_path(CODE/"stacking.py")
            and source["protocol"] == sha_path(REG) and source["role"] == "val_fit",
            "Stack provenance drift")
    return source["maps"]


def affine(p, values):
    z = p["intercept"] + math.fsum(w*values[j] for j,w in zip(p["indices"],p["weights"],strict=True))
    require(math.isfinite(z), "Invalid stack logit")
    return z


def learned_both(maps, candidate):
    subset = candidate.split("/")[0]
    return all(any(i >= 3 and w > 0 for i,w in zip(group[subset]["indices"],group[subset]["weights"],
                                                    strict=True)) for group in maps.values())


def margin(group, base, span, alt, maps, candidate):
    """Deployed scoring function uses only route and model margins, never gold metadata."""
    subset, mode = candidate.split("/")
    require(mode in MODES and subset in SUBSETS, "Unknown model")
    channel = maps[route(group)]
    primary = "teacher" if mode == "conditional" else subset
    raw = affine(channel[primary], [*base, *span])
    if mode == "raw" or alt is None:
        return raw
    other = affine(channel[subset], [*alt["base"], *alt["span"]])
    return max(raw, other)


def score(row, view, maps, model):
    if model == "v3_fused":
        return view["archive"]
    if model == "protectai_first512":
        return view["base"][1]
    if model == "protectai_local_max":
        return view["base"][2]
    return margin(row["g"],view["base"],row["span"],row.get("alt"),maps,model)


if __name__ == "__main__":
    train()
