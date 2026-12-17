from dataclasses import replace

import numpy as np
import pytest
from scipy.optimize import approx_fprime

from psx25.fusion import (
    PARAMS,
    TrainingRow,
    coordinates,
    fit_model,
    logit,
    objective,
    predict,
    recipe,
    weights_by_root,
)
from psxv2.observations import REFERENCE


def view_pair(f, g):
    def surface(x):
        return {"flags": [0, 1, 0, 0, 1], "lme": float(x).hex()}
    return {"scores": {REFERENCE[0]: float(f).hex(), REFERENCE[1]: float(g).hex()},
            "modern": {"full": surface(f), "within": surface(g), "main": float(f).hex(),
                       "pairs": [[float(f).hex(), float(f-g).hex()]],
                       "aligned": float(f).hex(), "gain": float(f).hex(), "local": float(g).hex(),
                       "hidden": (0.).hex(), "discrepancy": (0.).hex()},
            "specialist": {"full": surface(f), "within": surface(g)}, "cuts": [15]}


def examples():
    data = []
    for i in range(20):
        y = int(i > 12)
        x = coordinates(view_pair(i/3, i-11.), recipe())
        for _ in range(3 if i > 9 else 1):
            data.append(TrainingRow(str(i), "a"+str(i), "val_fit", y, "direct", x, str(i//2)))
    allowed = {r.row: (r.root, r.label, r.route, r.component) for r in data}
    return data, allowed


def test_signed_role_guard_and_weighted_roots():
    rows, allowed = examples()
    weights, counts = weights_by_root(rows)
    assert counts == {"0": 13, "1": 7}
    assert sum(weights) == pytest.approx(2.)
    assert weights[0] == pytest.approx(sum(weights[10:13]))
    for field in ({"fold": "val_select"}, {"fold": "calib"}, {"row": "other"},
                  {"label": 1}, {"component": "other"}, {"route": "indirect"}):
        with pytest.raises(PermissionError):
            fit_model([replace(rows[0], **field), *rows[1:]], allowed, recipe(), "fused", "direct")


def test_regularized_grads():
    spec = recipe()
    X = np.array([[1., 0., 4.], [1., 2., 1.], [1., -5., 3.], [1., 2., -4.]])
    label = np.array([1., 0., 1., 0.])
    mass = np.array([.3, .6, .7, .4])
    prior = np.array([1., 1.])
    b = np.array([-.5, .75, .9])
    func = lambda p: objective(p, X, label, mass, prior, spec)
    grad = approx_fprime(b, lambda p: func(p)[0], 1e-7)
    assert np.allclose(func(b)[1], grad, atol=1e-6)


def test_all_monotone_maps_and_deterministic_refit():
    rows, allowed = examples()
    spec = recipe()
    for method, names in PARAMS.items():
        model = fit_model(rows, allowed, spec, method, "direct")
        assert model == fit_model(rows, allowed, spec, method, "direct")
        x = coordinates(view_pair(1., 2.), spec, mode=method)
        value = logit(model, x)
        assert set(x) == set(names)
        for name in x:
            assert logit(model, {**x, name: x[name] + .01}) > value
        with pytest.raises(ValueError):
            logit({**model, "weights": dict.fromkeys(names, -1.)}, x)


def test_independence_from_cross_cut_and_other_model():
    spec = recipe()
    a, b = view_pair(1., 2.), view_pair(28., 2.)
    assert coordinates(a, spec) != coordinates(b, spec)
    assert coordinates(a, spec, local=True) == coordinates(b, spec, local=True)
    reduced = {"modern": a["modern"]}
    assert coordinates(reduced, spec, mode="solo") == coordinates(a, spec, mode="solo")
    for mode in ("solo", "fused"):
        models = {mode: {k: {"intercept": 0., "names": list(PARAMS[mode]),
                             "weights": dict.fromkeys(PARAMS[mode], 1.)}
                         for k in ("direct", "indirect")}}
        assert predict(a, "R", models, spec, mode+"_local") == predict(b, "R", models, spec, mode+"_local")
        assert predict(a, "R", models, spec, mode) < predict(b, "R", models, spec, mode)
    before = coordinates(a, spec)
    a["modern"]["pairs"][0][1] = (-.8).hex()
    after = coordinates(a, spec)
    assert before["signed_delta"] < after["signed_delta"] < 0
    assert all(before[k] == after[k] for k in before if k != "signed_delta")
    a["modern"] = {k: v for k, v in a["modern"].items() if k in ("hidden","discrepancy","full")}
    assert coordinates(a, spec, mode="specialist_routed") == coordinates(
        view_pair(1., 2.), spec, mode="specialist_routed")
