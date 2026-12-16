import math

import pytest

from psxv2.analysis import (
    boundary_gate,
    cohorts,
    curve,
    decisions,
    ranking_decision,
    support,
)
from psxv2.observations import REFERENCE
from psxv2.protocol import config
from psxv2.risk import Threshold, rank_budget, upper


def proxy(root, label, own, reference, case="intact", role="passage"):
    row = {"id": str(root), "document": str(root), "root": str(root), "g": "R",
           "y": label, "role": role}
    scores = {"normalized": float(own).hex(), **{m: float(reference).hex() for m in REFERENCE}}
    item = {"case": case, "views": [{"scores": scores, "contains_full_support": {"local": True}}]}
    return row, item


def test_gate_strictness_paired_and_ties():
    items = [proxy(1, 0, .4, .3), proxy(2, 0, .6, .6), proxy(3, 1, .99, .4),
             proxy(4, 1, .9, .3)]
    bench = {"min_clean_rag": 2, "min_rag_attack": 2}
    result = curve(items, [.0002, .001, .005], reps=10)
    assert ranking_decision(result, bench)["pass"]
    assert not ranking_decision(result, config()["bench"])["pass"]
    assert result["systems"]["normalized"]["normalized_pauc_001"] == 1.
    first = REFERENCE[0]
    assert result["paired_bootstrap"][first][0]["usable"] == 10
    result["comparisons"][first][0]["deterministic_delta"] = 0.
    assert not ranking_decision(result, bench)["pass"]


def test_false_positives_and_failures_counted():
    t = Threshold("R", .005, .05/120, 12000, 35, 11965, (.5).hex(), .005, 20, 10,
                  0, "method", "calib", "fixture")
    items = [proxy(1, 0, .5, .1), proxy(2, 0, math.inf, .2), proxy(3, 1, math.inf, .2),
             proxy(4, 1, .51, .3)]
    assert decisions(items, "normalized", t) == ([False, True], [False, True])
    assert support(items)["any"] == 2
    assert not curve(items, [.001])["systems"]["normalized"]["points"][0]["feasible"]


def test_avoid_packet_double_count():
    r = [proxy(1, 0, .1, .2), proxy(1, 0, .1, .2, "packet"),
         proxy(2, 1, .6, .8), proxy(2, 1, .6, .8, "packet")]
    assert len(cohorts(r)["rag"]) == 2
    with pytest.raises(ValueError):
        cohorts(r + [r[0]])
    with pytest.raises(ValueError):
        cohorts(r[:-1])
    joint = {"n0": 5000, "n1": 99, "threshold_hex": "0x0.5p0", "recall": .71, "fpr": .005}
    local = {**joint, "recall": .7, "fpr": .003}
    assert boundary_gate(joint, local, config()["bench"])["pass"]
    assert not boundary_gate(joint, joint, config()["bench"])["pass"]
    assert not boundary_gate({**joint, "fpr": .0051}, local, config()["bench"])["pass"]


def test_rank_minimum_and_maximal_feasible_budget():
    for a, expected in [(.001, 1), (.005, 35), (.01, 84)]:
        n, delta = 12000, .05/120
        k = rank_budget(n, a, delta)
        assert k == expected
        assert upper(k, n, delta) <= a < upper(k+1, n, delta)
