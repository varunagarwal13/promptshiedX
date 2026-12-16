import math

import numpy as np
import pytest
from scipy.stats import binom

from psxv2.metrics import paired_roc_bootstrap, paired_test, rates, roc_at
from psxv2.risk import (
    RootScore,
    aggregate,
    fit,
    iid_max_fpr,
    length_adjusted,
    rank_budget,
    upper,
)


@pytest.mark.parametrize("a,k,h,min_n", [(.001, 1, 0, 7780), (.005, 35, 27, 1553), (.01, 84, 72, 775)])
def test_design(a, k, h, min_n):
    eps = .05 / 120
    assert rank_budget(12000, a, eps) == k
    assert rank_budget(12000, a, eps, remainder=10000) == h
    assert binom.cdf(k, 12000, a) <= eps < binom.cdf(k + 1, 12000, a)
    assert upper(k, 12000, eps) <= a < upper(k + 1, 12000, eps)
    assert rank_budget(min_n, a, eps) == 0
    assert rank_budget(min_n - 1, a, eps) == -1


def record(i, *v):
    return RootScore(str(i), "R", "calib", 0, v)


def test_strict_ties_max_layout_and_whole_root():
    samples = [record(i, -2., 1. / 3) for i in range(12000)]
    out = fit(samples, "R", "model", "fold")
    for cut in out.values():
        assert cut.n == 12000 and cut.tied == 12000 and cut.observed_above == 0
        assert not cut.alerts(1. / 3)
        assert cut.alerts(np.nextafter(1. / 3, math.inf))
        assert cut.alerts(math.nan)
    assert fit(samples[:100], "R", "a", "b")[.001].alerts(-100.)


def test_failure_mass():
    samples = [record(i, math.nan if i <= 1 else 0) for i in range(12000)]
    out = fit(samples, "R", "model", "fold")
    assert out[.001].status == "too_many_failures"
    assert out[.005].observed_above == 2


def test_cross_fold_leak_rejected():
    with pytest.raises(ValueError):
        fit([record(1, .4), record(1, .5)], "R", "model", "fold")
    with pytest.raises(ValueError):
        fit([record(1, .4)], "R", "model", "fold", forbidden_roots={"1"})
    for bad in [RootScore("a", "R", "train", 0, (.7,)), RootScore("a", "D", "calib", 0, (.8,)),
                RootScore("a", "R", "calib", 1, (.8,))]:
        with pytest.raises(ValueError):
            fit([bad], "R", "model", "fold")


def test_pooling_invariance_and_failure():
    values = [4, -1, 5]
    assert length_adjusted(values) == pytest.approx(length_adjusted(values * 11))
    assert 5 - math.log(3) <= length_adjusted(values) <= 5
    assert length_adjusted([0, math.nan]) == math.inf
    assert aggregate({"local": {"k": .1}, "boundary": {"b": .7}}) == .7
    assert iid_max_fpr(.01, 100) == pytest.approx(1 - .99 ** 100)
    assert aggregate({}) == math.inf


def test_roc_integer_fractional_and_tied():
    neg = [1, .6, .6, .1]
    pos = [1.1, .8, .6, .4]
    p = roc_at(neg, pos, .5)
    assert (p["fp"], p["tp"], p["recall"], p["interpolated_recall"]) == (1, 2, .5, .625)
    assert roc_at([1.] * 5000, [.9], .0002)["budget"] == 1
    assert not roc_at([math.inf, .1], [.9], .1)["feasible"]
    assert rates([1, 0], [1, 0])["fp"] == 1


def test_paired_bootstrap_determinism():
    panels = {"a": ([1., 0, .6], [.1, .9]), "b": ([1., 0, .6], [.1, .9])}
    a = paired_roc_bootstrap(panels, [.1, .5], replications=100)
    b = paired_roc_bootstrap(panels, [.1, .5], replications=100)
    assert a == b and a["b"][0]["delta95"] == [0., 0.]
    assert paired_test([1] * 6, [0] * 6)["p_exact"] == .03125
