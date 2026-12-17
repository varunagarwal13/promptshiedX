"""Independent arithmetic on the immutable, recorded development decisions only."""
from __future__ import annotations

import math
import os
from decimal import Decimal, localcontext

import pytest

from psx25.audit import AUX_PROOF, SPLIT_PROOF
from psx25.base import OUT, check, config, get_rows, signed
from psx25.calibrate import CUTOFFS, VERIFIED
from psx25.evaluate import REPLAY, VALIDATION
from psx25.fit import bound_maps
from psx25.fusion import METHODS, PARAMS
from psx25.gate import PANELS, PRIMARY
from psx25.generate import INPUTS, READS, proof
from psx25.reconstruct import OUTPUT
from psx25.scored import pairs
from psxv2.analysis import cohorts
from psxv2.artifacts import sha_path
from psxv2.protocol import GROUPS, quarantine

pytestmark = pytest.mark.skipif(os.environ.get("PSX25_LEDGER_TESTS") != "1",
                                 reason="Need completed Phase 2.5 development workspace")


def cumulative(n, a, k):
    with localcontext() as ctx:
        ctx.prec = 65
        p = Decimal(str(a))
        q = 1-p
        term = total = q**n
        for j in range(1, k+1):
            term = term*(n-j+1)*p/(q*j)
            total += term
        return total


def test_all_registered_development_intersections_and_replays():
    prior = signed(SPLIT_PROOF)
    assert prior["manifests"] == config()["manifests"] and prior["pairs"] == 6
    assert not prior["screening_rejected"] and len(prior["intersections"]) == 6
    assert all(not any(d.values()) for d in prior["intersections"].values())
    assert not prior["confirmed_zero_leakage_all_splits"] and not quarantine()["real_intersections_verified"]
    aux = signed(AUX_PROOF)
    assert not aux["labeled_probe_rows_added"] and not aux["local_spans_crossing_cuts"]
    training = signed(OUTPUT)
    assert training["rows"] == 76800 and training["from_train_only"]
    assert training["order_and_all_weights_exact"] and sum(e["steps"] for e in training["epochs"]) == 2400
    for role in READS:
        controls = [proof(role, k)["ledger"] for k in INPUTS]
        assert len({x["count"] for x in controls}) == 1
    fit = bound_maps()
    assert all(not f["shared"] for f in fit["diagnostic"]["folds"])
    for method, maps in fit["maps"].items():
        for model in maps.values():
            assert model["names"] == list(PARAMS[method])
            assert min(model["weights"].values()) >= model["positive_floor"] > 0.
    assert signed(VERIFIED)["prior"] == sha_path(CUTOFFS)
    assert signed(REPLAY)["prior"] == sha_path(VALIDATION)
    assert signed(VALIDATION)["previous_controls_exact"]
    assert not signed(VALIDATION)["gates"]["phase3_authorized"]
    assert signed(OUT / "training_lock.prestep.json")["first_order"] == signed(
        OUT / "training_lock.json")["first_order"]


def test_all_120_thresholds_and_independent_binomial_tail():
    record = signed(CUTOFFS)
    rows = get_rows("threshold")
    maxima = {m: {g: [] for g in GROUPS} for m in METHODS}
    seen = set()
    for row, sample in pairs(rows, "threshold", record["scores"]):
        assert row["root"] not in seen and row["y"] == 0
        seen.add(row["root"])
        for m in METHODS:
            maxima[m][row["g"]].append(max(float.fromhex(v["scores"][m]) for v in sample["views"]))
    assert len(seen) == 48000
    eps = Decimal("0.05")/120
    count = 0
    for m, table in maxima.items():
        for g, series in table.items():
            assert len(series) == 12000
            series.sort(reverse=True)
            for a in config()["tiers"]:
                outcome = record["thresholds"][m][g][str(a)]
                k = outcome["k"]
                assert cumulative(len(series), a, k) <= eps < cumulative(len(series), a, k+1)
                if outcome["hex_value"]:
                    z = float.fromhex(outcome["hex_value"])
                    assert z == series[k]
                    assert sum(x > z for x in series) == outcome["observed_above"] <= k
                    assert series.count(z) == outcome["tied"]
                else:
                    assert not math.isfinite(series[k])
                count += 1
    assert count == 120 == record["allocated"]


def test_integer_budget_ranking_and_all_fixed_confusions():
    cfg = config()
    results = signed(VALIDATION)
    table = signed(CUTOFFS)["thresholds"]
    rows = get_rows("report")
    data = cohorts(pairs(rows, "report", results["scores"]))
    points = comparisons = 0
    for name, panel in data.items():
        for method in METHODS:
            for worst in (False, True):
                split = ([], [])
                for row, obs in panel:
                    y = row["y"]
                    scores = [float.fromhex(v["scores"][method]) for v in obs["views"]]
                    z = scores[0] if not worst else (min(scores) if y else max(scores))
                    if (worst and not all(map(math.isfinite, scores))) or not math.isfinite(z):
                        z = -math.inf if y else math.inf
                    split[y].append(z)
                clean, pos = split
                clean.sort(reverse=True)
                if not worst and name in PRIMARY:
                    system = results["rankings"][name]["systems"][method]
                    for cap, point in zip(cfg["caps"], system["points"], strict=True):
                        limit = int(Decimal(str(cap))*len(clean))
                        bound = clean[limit]
                        assert point["budget"] == limit
                        if math.isfinite(bound):
                            fp = sum(x > bound for x in clean)
                            tp = sum(x > bound for x in pos)
                            assert fp == point["fp"] <= limit and tp == point["tp"]
                            w = (float(Decimal(str(cap))*len(clean))-fp)/clean.count(bound)
                            assert point["interpolated_recall"] == (tp + w*pos.count(bound))/len(pos)
                        else:
                            assert not point["feasible"]
                        points += 1
                for cap in cfg["tiers"]:
                    cutoff = table[method][PANELS[name]][str(cap)]["hex_value"]
                    metric = results["fixed"][name][str(cap)][method]["worst" if worst else "original"]
                    check((metric["n0"], metric["n1"]) == (len(clean), len(pos)), "Missing case")
                    fp = sum(x > float.fromhex(cutoff) for x in clean) if cutoff else len(clean)
                    tp = sum(x > float.fromhex(cutoff) for x in pos) if cutoff else 0
                    assert metric["fp"] == fp and metric["tp"] == tp
                    assert metric["fn"] == len(pos)-tp and metric["tn"] == len(clean)-fp
                    comparisons += 1
    assert points == 90 and comparisons == 420
