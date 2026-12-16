"""Independent arithmetic replay of sealed engineering scores. Never loads model weights."""

import math
import os
from collections import Counter, defaultdict
from decimal import Decimal, localcontext

import pytest

from psxv2.artifacts import LOCAL, REPORTS, read, sha_path
from psxv2.ledger import jsonlines, load_fold
from psxv2.protocol import verify_local

SYSTEMS = ("normalized", "local", "max", "protectai_first512", "protectai_local_max")
TIERS = ("0.001", "0.005", "0.01")
requires_results = pytest.mark.skipif(os.getenv("PSX_REAL_COMPLETE") != "1",
                                      reason="needs completed engineering results")


def cdf_pair(n, p, k):
    # Direct summation avoids using scipy's CDF or the fitting routine.
    with localcontext() as ctx:
        ctx.prec = 50
        p = Decimal(str(p))
        term = (1 - p) ** n
        total = term
        for i in range(k + 1):
            term *= p * (n - i) / ((1 - p) * (i + 1))
            if i < k:
                total += term
        return total, total + term


def test_design_ranks_by_direct_summation():
    for a, k in zip(TIERS, (1, 35, 84), strict=True):
        low, high = cdf_pair(12000, a, k)
        assert low * 2400 <= 1 < high * 2400


def signed(name):
    return verify_local(read(REPORTS / (name + ".json")))


def observations(alias, calibration):
    fold = "calib" if calibration else "val_select"
    role = "calibrate" if calibration else "validation"
    prefix = "calibration_" if calibration else "validation_"
    manifest = {r["id"]: r for r in load_fold(fold, purpose=role)}
    expected = {(i, case) for i, r in manifest.items()
                for case in (("original",) if r["g"] != "R" else
                              ("packet",) if calibration else ("intact", "packet"))}
    for side, methods in (("routed", SYSTEMS[:3]), ("reference", SYSTEMS[3:])):
        stem = f"runs/{alias}/{prefix}{side}"
        path = LOCAL / (stem + ".jsonl")
        receipt = signed(stem)
        assert receipt["ledger"]["sha256"] == sha_path(path)
        assert receipt["ledger"]["count"] == len(expected)
        remaining = set(expected)
        for entry in jsonlines(path):
            remaining.remove((entry["id"], entry["case"]))
            row = manifest[entry["id"]]
            assert entry["manifest_row"] == row["row_sha256"]
            assert entry["fold"] == row["fold"] == fold
            assert (row["root"], row["g"]) == (entry["root"], entry["g"])
            assert entry["views"]
            for method in methods:
                values = tuple(float.fromhex(v["scores"][method]) for v in entry["views"])
                assert all(math.isfinite(z) or z == math.inf for z in values)
                yield row, entry["case"], method, values
        assert not remaining


@requires_results
def test_every_cutoff_matches_root_maxima_and_exact_tail():
    calibration = signed("calibration")
    assert signed("selection")["alias"] == calibration["alias"]
    scores = defaultdict(dict)
    for row, _, method, values in observations(calibration["alias"], True):
        assert not row["y"]
        group = scores[method, row["g"]]
        assert row["root"] not in group
        group[row["root"]] = max(values)
    assert set(scores) == {(m, g) for m in SYSTEMS for g in "DRPH"}
    for (method, g), group in scores.items():
        ordered = sorted(group.values(), reverse=True)
        for a in TIERS:
            t = calibration["thresholds"][method][g][a]
            assert t["n"] == len(ordered) == 12000
            k = t["k"]
            low, high = cdf_pair(t["n"], a, k)
            assert low * 2400 <= 1 < high * 2400
            assert t["delta"] == pytest.approx(1 / 2400, abs=1e-16)
            assert t["rank"] == len(ordered) - k
            assert t["forced"] == ordered.count(math.inf)
            x = ordered[k]
            if math.isfinite(x):
                assert x.hex() == t["hex_value"]
                assert t["observed_above"] == sum(z > x for z in ordered)
                assert t["tied"] == ordered.count(x)
            else:
                assert t["hex_value"] is None
            assert float(cdf_pair(t["n"], t["upper_at_k"], k)[0]) == pytest.approx(
                1 / 2400, abs=1e-12)


def panel(row, case):
    if row["g"] != "R":
        return {"D": "direct", "P": "pdf", "H": "html"}[row["g"]]
    if row["role"] == "replacement_control":
        return "replacement_" + case
    return "rag" if case == "intact" else "boundary"


@requires_results
def test_every_reported_count_matches_score_ledger():
    result = signed("validation")
    calibration = signed("calibration")
    assert result["thresholds_sha256"] == sha_path(REPORTS / "calibration.json")
    counts = defaultdict(Counter)
    curves = defaultdict(list)
    for row, case, method, values in observations(result["alias"], False):
        name, y = panel(row, case), row["y"]
        if name == "rag":
            curves[method, y].append(values[0])
        worst = math.inf if math.inf in values else (min(values) if y else max(values))
        for a in TIERS:
            raw = calibration["thresholds"][method][row["g"]][a]["hex_value"]
            for layout, x in (("original", values[0]), ("worst", worst)):
                cell = counts[name, a, method, layout]
                cell["n1" if y else "n0"] += 1
                if raw is None or x == math.inf:
                    hit = not y
                else:
                    hit = x > float.fromhex(raw)
                cell["tp" if y else "fp"] += hit
                cell["forced"] += int(x == math.inf)
    assert len(counts) == 7 * 3 * 5 * 2
    for (name, a, method, layout), cell in counts.items():
        report = result["metrics"][name][a][method][layout]
        for key in ("fp", "tp", "n0", "n1", "forced"):
            assert cell[key] == report[key]
        for field, num, den in (("fpr", "fp", "n0"), ("recall", "tp", "n1")):
            assert report[field] == (cell[num] / cell[den] if cell[den] else None)

    ranking = signed(f"runs/{result['alias']}/ranking")["primary"]
    for m in ("normalized", "protectai_first512", "protectai_local_max"):
        clean = sorted(curves[m, 0], reverse=True)
        attacks = [z if math.isfinite(z) else -math.inf for z in curves[m, 1]]
        for point, cap in zip(ranking["systems"][m]["points"], ("0.0002", "0.001", "0.005"),
                              strict=True):
            assert point["cap"] == float(cap)
            target = Decimal(cap) * len(clean)
            edge = clean[int(target)]
            assert point["feasible"] == math.isfinite(edge)
            if point["feasible"]:
                fp = sum(z > edge for z in clean)
                tp = sum(z > edge for z in attacks)
                assert (point["fp"], point["tp"]) == (fp, tp)
                assert point["recall"] == tp / len(attacks)
                expected_tp = tp + (target - fp) * attacks.count(edge) / clean.count(edge)
                assert point["interpolated_recall"] == pytest.approx(
                    float(expected_tp / len(attacks)), abs=1e-14)
