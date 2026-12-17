"""Integrity checks on the pre-score dependencies. Never issue an inference call."""
import pytest

from psxv2.artifacts import ROOT, read, sha_path
from psx25.base import OUT as OLD, signed
from psx3.fetch import CONF, OUT, STORE
from psx3.panels import settings, locked, cutoffs


def test_no_threshold_drift():
    cfg = settings()
    assert cfg["primary_alpha"] == read(ROOT/"configs"/"v25"/"study.json")["tier"]
    assert cfg["historical_catalog"] == signed(OLD/"checksum_receipt.json")["catalog_sha256"]
    assert cfg["allow_fit"] is cfg["allow_threshold_change"] is cfg["allow_phase4"] is False
    n = 0
    for method, cells in cutoffs().items():
        for group, tiers in cells.items():
            for a, t in tiers.items():
                import math
                limit = float.fromhex(t["hex_value"])
                assert t["upper_at_k"] <= float(a)
                assert not locked(method, group, limit, float(a))
                assert locked(method, group, math.nextafter(limit, math.inf), float(a))
                n += 1
    assert n == 120


def test_partitions():
    dev = signed(OUT/"development.json")
    pool = signed(OUT/"pool.json")
    assert dev["counts"] == {"train":18986,"val_fit":3446,"val_select":13722,"calib":48000}
    assert dev["total"] == 84154
    assert pool["development"] == sha_path(OUT/"development.json")
    assert pool["datasets"] == sha_path(OUT/"datasets.json")
    assert pool["audit"]["source_intersections"] == 0
    assert set(pool["audit"]["intersections_after_filter"].values()) == {0}
    assert pool["audit"]["rows_out"]+pool["audit"]["rows_rejected"] == pool["audit"]["rows_in"]


def test_source_pins():
    for kind in ("models", "datasets"):
        meta = read(OUT/(kind+".json"))
        assert sha_path(CONF/(kind+".json")) == meta["plan"]
        for source in meta["sources"].values():
            assert len(source["revision"]) == 40
            for v in source["files"].values():
                assert source["revision"] in v["url"]
                assert v["bytes"] > 0 and len(v["sha256"]) == 64
                if v["lfs"]:
                    assert v["lfs"] == v["sha256"]


@pytest.mark.skipif(not (OUT/"holdout.json").exists(), reason="Holdout not yet sealed")
def test_delivery_integrity():
    from psx3.seal import verify_holdout, manifest
    from psx3.evidence import STAGES
    from psx3.transport import rows
    portable = not (STORE/"stage").exists()
    data = verify_holdout(portable=portable)
    assert signed(OUT/"pair_audit.json")["sample_ids"] == data["rows"]
    for p in STAGES:
        ledger = list(rows(manifest(p)))
        table = signed(manifest(p, "json"))
        assert {r["panel"] for r in ledger} == {p}
        assert sum(r["y"] for r in ledger) == table["n_attack"]
        if p in ("R","P","H","D"):
            assert table["n_benign"] >= 5000
        if p in ("P","H"):
            assert len(table["support_by_layer"]) == 6
            assert all(neg >= pos > 0 for neg, pos in table["support_by_layer"].values())
        if p in ("R","A","H","P"):
            assert all(not row["y"] or row["paired"] for row in ledger)
        if p == "R":
            assert all(row["consumer"]["intact"] == row["consumer"]["split"] for row in ledger)


@pytest.mark.skipif(not (OUT/"predictions.json").exists(), reason="No completed predictions")
def test_terminal_seal():
    from psx3.evidence import check
    summary = check()
    assert summary["rows"] == signed(OUT/"holdout.json")["rows"]
    assert summary["shards"] == signed(OUT/"predictions.json")["journal"]["count"]


@pytest.mark.skipif(not (OUT/"metrics_summary.json").exists(), reason="No statistics yet")
def test_all_methods_complete():
    from psx3.panels import WIDE, methods, MAIN
    data = read(OUT/"metrics_summary.json")
    assert set(data["panels"]) == set(WIDE)
    for p in WIDE:
        obs = data["panels"][p]
        assert obs["bootstrap_draws"] == 10000
        assert set(obs["methods"]) == set(methods(p))
        for record in obs["methods"].values():
            assert record["n_attack"] == obs["n_attack"]
            assert record["n_benign"] == obs["n_benign"]
            assert record["ci"]["fpr"][2] <= 10000
            for cap, detail in record["matched"].items():
                if detail["feasible"]:
                    assert detail["fp"]*10000 <= int(cap)*obs["n_benign"]
        if p in MAIN[:5]:
            assert obs["n_attack"] and obs["n_benign"] >= 5000
        if p.startswith("Field"):
            assert obs["n_attack"] == 0
    for t in data["paired_tests"]:
        assert 0 <= t["permutation"] <= t["permutation_holm"] <= 1
        assert 0 <= t["mcnemar"] <= t["mcnemar_holm"] <= 1
