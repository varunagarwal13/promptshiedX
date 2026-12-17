from copy import deepcopy
from dataclasses import replace

import pytest

from psx25 import base, tables
from psx25.base import config, get_rows
from psx25.calibrate import build, grouped, verify_cell
from psx25.diagnose import table as transitions
from psx25.evaluate import (
    curve_with_uncertainty,
    fixed_results,
    match_controls,
    rank_details,
)
from psx25.figure import render
from psx25.fusion import METHODS, TARGETS
from psx25.gate import PANELS, PRIMARY, gate
from psx25.generate import targets
from psx25.scored import path
from psxv2.metrics import roc_at
from psxv2.observations import REFERENCE
from psxv2.risk import RootScore, Threshold, fit, upper


def test_reject_wrong_roles_and_incomplete_locks(tmp_path, monkeypatch):
    monkeypatch.setattr(base, "OUT", tmp_path)
    monkeypatch.setattr(base, "load_fold", lambda *args: pytest.fail("Premature load"))
    for bad in ("test", "../..", "calib", "report_reference", "validation", "sealed"):
        with pytest.raises(PermissionError):
            targets(bad, "modern")
        with pytest.raises(PermissionError):
            path(bad)
    for bad in ("threshold", "report"):
        with pytest.raises(FileNotFoundError):
            get_rows(bad)


def test_order_statistics_are_disjoint_strict_and_adequately_budgeted():
    cfg = config()
    roots = [RootScore(str(j), "R", "calib", 0, (0., float(j))) for j in range(12000)]
    info = fit(roots, "R", "m", cfg["manifests"]["calib"], alphas=cfg["tiers"])
    assert len(METHODS)*4*len(cfg["tiers"]) == cfg["cells"] == 120
    for a, k in zip(cfg["tiers"], (1, 35, 84), strict=True):
        t = info[a]
        verify_cell(t, "R", a, "m", cfg)
        assert t.k == t.observed_above == k
        assert upper(k, t.n, t.delta) <= a < upper(k+1, t.n, t.delta)
        assert t.alerts(12000-k) and not t.alerts(11999-k) and t.alerts(float("nan"))
        with pytest.raises(ValueError):
            verify_cell(replace(t, k=k+1), "R", a, "m", cfg)
    tied = fit([replace(x, views=(1., 2.)) for x in roots], "R", "m", "fold")
    assert not tied[.001].alerts(2.) and tied[.001].tied == 12000
    with pytest.raises(ValueError):
        fit(roots, "R", "m", "fold", forbidden_roots={"11"})
    with pytest.raises(ValueError):
        fit(roots+[roots[0]], "R", "m", "fold")


def test_missing_threshold_forces_intervention():
    a = RootScore("a", "D", "calib", 0, (2.,))
    t = fit([a], "D", "m", "fold")[.001]
    assert t.hex_value is None and t.status == "insufficient_roots" and t.alerts(-99.)
    for bad in (replace(a, fold="val_fit"), replace(a, label=1), replace(a, fold="val_select")):
        with pytest.raises(ValueError):
            fit([bad], "D", "m", "fold")


def test_whole_root_layout_and_fold_guards():
    v = {"root": "a", "fold": "calib", "g": "R"}
    row = {**v, "y": 0}
    sample = {**v, "case": "packet", "views": [{"scores": dict.fromkeys(METHODS, x)}
                                               for x in ("0x1p-2", "0x1p+1")]}
    roots, counts = grouped([(row, sample)], set())
    assert counts["R"] == {"2": 1}
    assert all(roots[k]["R"][0].worst() == 2. for k in METHODS)
    for mixed in ({**row, "y": 1}, {**row, "fold": "val_fit"}, {**row, "root": "u"}):
        with pytest.raises(ValueError):
            grouped([(mixed, sample)], set())
    with pytest.raises(ValueError):
        grouped([(row, sample)], {"a"})
    with pytest.raises(ValueError):
        grouped([(row, sample)]*2, set())


def test_deterministic_caps_do_not_round_up_or_split_ties():
    a = roc_at([1.]*4966, [0., 1., 2.], .0002)
    assert a["budget"] == a["fp"] == 0 and a["tp"] == 1 and a["tied_negative"] == 4966
    b = roc_at([2., 2., 1., 0.], [2., 3., 4.], .25)
    assert b["budget"] == 1 and b["fp"] == 0 and b["tp"] == 2
    assert b["interpolated_recall"] == pytest.approx(2.5/3)
    assert not roc_at([float("nan")], [1.], .001)["feasible"]


def synthetic_decisions():
    points = {p: {"systems": {m: {"points": [
        {"n0": 6000, "n1": 836, "budget": int(cap*6000), "fp": 0, "cap": cap,
         "tp": 720 + int(m == "fused"), "feasible": True}
        for cap in config()["caps"]]} for m in TARGETS}} for p in PRIMARY}
    data = {m: {"original": {"n0": 6000, "n1": 836, "fp": 6, "fpr": .001,
                             "tp": 700 + int(m == "fused"), "recall": (700 + int(m == "fused"))/836,
                             "threshold_hex": (1.).hex()}} for m in METHODS}
    return points, {name: {str(t): deepcopy(data) for t in config()["tiers"]} for name in PRIMARY}


def test_gate_includes_zero_fp_cap_and_rejects_ties():
    cfg = config()
    points, fixed = synthetic_decisions()
    ok = gate(points, fixed, cfg)
    assert ok["engineering_pass"] and not ok["phase3_authorized"]
    assert ok["packet"]["pass"] and not ok["confirmatory_pass"]
    points["direct"]["systems"][REFERENCE[1]]["points"][0]["tp"] += 1
    bad = gate(points, fixed, cfg)
    assert bad["matched"]["wins"] == 8 and not bad["engineering_pass"]
    points, fixed = synthetic_decisions()
    fixed["direct"]["0.005"]["fused"]["original"]["fpr"] = .005
    assert not gate(points, fixed, cfg)["direct"]["pass"]
    fixed["boundary"]["0.001"]["fused_local"]["original"]["tp"] = 701
    assert not gate(points, fixed, cfg)["packet"]["pass"]


def test_end_to_end_metrics_on_artificial_logits(tmp_path, monkeypatch):
    cfg = {**config(), "bootstrap": 80}
    panels = {}
    for name, group in PANELS.items():
        controls = name.startswith("replacement")
        values = []
        for i in range(3 if controls else 15):
            y = int(i >= 12)
            key = str(i + 12 if controls else i)
            r = {"root": key, "y": y, "g": group, "sources": ["marker"], "document": key,
                 "host": key, "role": "replacement_control" if controls else "original",
                 "provenance": [{"style": "synthetic"}]}
            scores = {k: float(y + (i % 3)/5 + (k == "fused")/20).hex() for k in METHODS}
            values.append((r, {"views": [{"scores": scores}]}))
        panels[name] = values
    root_data = {k: {g: [RootScore(str(j), g, "calib", 0, (.7,)) for j in range(12000)]
                     for g in "DRPH"} for k in METHODS}
    record = build({"study": cfg, "method_sha256": dict.fromkeys(METHODS, "fixed")}, root_data)
    thresholds = {m: {g: {float(a): Threshold(**v) for a, v in group.items()}
                      for g, group in table.items()} for m, table in record.items()}
    result, tests = fixed_results(panels, thresholds, cfg)
    assert result["direct"]["0.005"]["fused"]["original"]["tp"] == 3
    assert tests["rag"][REFERENCE[0]]["clean_flags"]["p_holm12"] == 1.
    observed = match_controls(panels, thresholds, cfg)
    assert observed["boundary"]["methods"]["solo"]["attack_only"] == 3
    panel = panels["rag"]
    clusters = {str(i): str(i) for i in range(15)}
    a = curve_with_uncertainty(panel, clusters, cfg)
    assert a == curve_with_uncertainty(panel, clusters, cfg)
    assert a["paired_bootstrap"]["solo"][0]["delta95"] == [0., 0.]
    assert rank_details(panel, cfg["caps"])[0]["paired"]["solo"]["both"] == 3
    report = {"fixed": result, "paired_mcnemar": tests, "matched_hosts": observed,
              "rankings": dict.fromkeys(PRIMARY, a)}
    extra = {"fixed": {key: {"pre_fit_audit": {}} for key in PRIMARY}}
    manifest = tmp_path / "synthetic.txt"
    manifest.write_text("fixture", encoding="utf-8")
    monkeypatch.setattr(tables, "VALIDATION", manifest)
    monkeypatch.setattr(tables, "DESTINATION", manifest)
    assert len(list(tables.roc_rows(report))) == 90
    op = list(tables.operating_rows(report, cfg))
    assert len(op) == 420 and len(tables.csv_bytes(op).splitlines()) == 421
    svg = render({**report, "role": "val_select", "release": False})
    assert svg.count(b"<circle ") == 19 and b"ProtectAI local max" in svg
    summary = tables.detail(report, extra, cfg)
    assert b"ProtectAI local max" in summary and b"0.02%" in summary
    assert transitions({"a": True, "b": False}, {"a": False, "b": True})["current_only"] == 1
    with pytest.raises(ValueError):
        transitions({"extra": True}, {"unknown": True})
