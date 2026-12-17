"""Analytic controls only. These tests do not load any PSX encoder."""
import numpy as np
import pytest
from sklearn.metrics import average_precision_score, roc_auc_score

from psx3.metrics import (CAPS, METRICS, Ordered, Scores, comparison, flip, holm, draws,
                          interval, upper95)


def test_ties_unsplittable_and_exact_budgets():
    y = np.r_[np.ones(3), np.zeros(5000)].astype(bool)
    s = np.r_[4., 3., 2., 3., 2., 2., np.zeros(4997)]
    a, flags = Ordered(y, Scores(s, s > 2)).point(masks=True)
    assert a["tp"] == 2 and a["fp"] == 1
    assert a["matched"]["2"]["tp"] == 2 and a["matched"]["2"]["fp"] == 1
    assert [a["matched"][str(c)]["allowed_fp"] for c in CAPS] == [1, 5, 25, 50]
    assert a["matched"]["10"]["tp"] == 3
    assert int(flags["r2"].sum()) == 3


def test_constant_absent_and_failure():
    s = np.zeros(4)
    y = np.array([1, 1, 1, 0], bool)
    a = Ordered(y, Scores(s, s > 0)).point()
    assert a["auroc"] == .5 and a["auprc"] == .75 and a["matched"]["2"]["recall"] == 0
    b = Ordered(~np.ones(4, bool), Scores(s, s > 0)).point()
    assert b["auroc"] is b["auprc"] is b["matched"]["2"]["recall"] is None
    bad = np.array([1., np.nan, -1., np.nan])
    c = Ordered(y, Scores(bad, bad > 0)).point()
    assert c["tp"] == 1 and c["fp"] == 1 and not c["matched"]["2"]["feasible"]
    assert c["unavailable_attack"] == c["unavailable_benign"] == 1
    assert 0 < upper95(0, 1000) < .003


@pytest.mark.parametrize("size", [17, 1000])
def test_actual_bootstrap_reranks(size):
    rng = np.random.default_rng(872)
    y = rng.random(size) < .31
    s = rng.integers(-50, 50, size).astype(float)
    s[rng.random(size) < .003] = np.nan
    c = np.arange(size)//3
    rule = Ordered(y, Scores(s, s > .5))
    for _, w, n, m in draws(y, c, 41, 321, step=13):
        actual = rule.bootstrap(w, n, m)
        for q, mult in enumerate(w):
            idx = np.repeat(np.arange(len(y)), mult)
            yy, ss = y[idx], s[idx]
            rep = Ordered(yy, Scores(ss, ss > .5))
            d = rep.point()
            expected = [d[k] for k in METRICS[:4]]+[d["matched"][str(k)]["recall"] for k in CAPS]
            np.testing.assert_allclose(actual[q], np.asarray(expected, float), atol=1e-12, equal_nan=True)
            ok = np.isfinite(ss)
            if len(np.unique(yy[ok])) == 2:
                assert abs(d["auroc"]-roc_auc_score(yy[ok], ss[ok])) < 1e-12
                assert abs(d["auprc"]-average_precision_score(yy[ok], ss[ok])) < 1e-12
            for cap in CAPS:
                m = d["matched"][str(cap)]
                if m["feasible"]:
                    assert 10000*m["fp"] <= cap*d["n_benign"]


def test_exact_paired_null_and_holm():
    assert flip([1, 1, 1], 10000, 1)[0] == .25
    assert flip([1, -1], 10000, 1)[0] == 1.
    r = comparison(np.array([1]*10), np.array([0]*10), np.zeros(10), 10000, 8)
    assert r["mcnemar"] < .01 and r["permutation"] == 1
    p = [{"v": .02}, {"v": .001}, {"v": .015}]
    holm(p, "v")
    assert [r["v_holm"] for r in p] == [.03, .003, .03]
    assert interval(np.array([np.nan, 0., 0.])) == [0., 0., 2]
