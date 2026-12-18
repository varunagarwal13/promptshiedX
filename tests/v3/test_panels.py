"""Mechanics of the statistical pipeline, using hand-set artificial margins only."""
import pytest

from psx3.analyze import evaluate
from psx3.diagnostics import coverage
from psx3.panels import Panel, WIDE, methods, cutoffs, ORIGIN, settings
from psx3.transport import encode


def toy(name):
    labels, records = [], []
    for i in range(10):
        panel = ORIGIN.get(name, "FH" if i % 2 else "FP")
        outcomes = (0,) if panel.startswith("F") else (0, 1)
        for y in outcomes:
            unit = str(i)
            g = "D" if name == "Authority" and not y else "R" if name == "Authority" else panel[-1]
            val = (9. if (i+y)%3 else -3.).hex()
            views = ["native"]
            if panel == "D":
                views.append("clamp_R")
            if panel == "R":
                views = ["intact", "split", "clamp_D"]
            if panel[-1] in ("H", "P"):
                views.extend(["plain", "aux"])
            labels.append({"y": y, "panel": panel, "unit": unit, "paired": len(outcomes) == 2,
                           "cluster": str(i//2), "layer": "artificial", "source": "simulated",
                           "style": "control", "family": "abstract", "host": None, "words": 5,
                           "support": {k: [[2, 7]] for k in views}})
            records.append({"standard": {"keywords": val, "no_defense": float(0).hex(),
                                         "tfidf": float(.5).hex(), "piguard": val, "deepset": val},
                            "views": {k: {"g": k[-1] if k.startswith("clamp") else g,
                                          "m_raw": val, "scores": {v: val for v in [*cutoffs(), "boundary"]},
                                          "top": {"intervals": [[1, 6]]}} for k in views}})
    return Panel(name, labels, records)


@pytest.mark.parametrize("name", WIDE)
def test_all_panels_no_scorer(name, monkeypatch):
    monkeypatch.setitem(settings(), "draws", 24)
    data = toy(name)
    rec, tests, details = evaluate(data, 24, 131, 132)
    assert set(rec["methods"]) == set(methods(name))
    assert len(encode([rec, tests, details]))
    assert rec["methods"]["no_defense"]["ci"]["fpr"] == [0, 0, 24]
    if name.startswith("Field"):
        assert rec["methods"]["fused"]["auroc"] is None
    if name == "Authority":
        assert rec["authority"]["fused_all_D"]["both_correct"] == 0
    if name == "Split":
        assert any(t["reference"] == "boundary" for t in tests)
    if name in ("HTML", "PDF"):
        assert any(t["reference"] == "parsermax" for t in tests)


def test_overlap():
    assert coverage([[2, 5], [6, 8]], [[2, 7]]) == (1, 2/3, .8)
    assert coverage([[1, 7]], []) == (0, 0, 0)
    assert coverage([[1, 7], [6, 8]], [[6, 8]]) == (1, 2/7, 1)


def test_shared_success_denominator():
    d = toy("PDF")
    d.outputs[0]["views"]["native"] = {"failure": "synthetic"}
    d = Panel("PDF", d.gold, d.outputs)
    rec, _, _ = evaluate(d, 64, 131, 132)
    assert rec["methods"]["fused"]["unavailable_benign"] == 1
    assert rec["methods"]["fused"]["matched"]["2"]["feasible"] is False
    assert rec["methods"]["first"]["unavailable_benign"] == 0
    assert all(x["n_benign"] == 9 for x in rec["common_success"]["methods"].values())
    assert rec["common_success"]["methods"]["fused"]["matched"]["2"]["feasible"]
