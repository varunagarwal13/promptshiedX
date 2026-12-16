"""Real checks are opt-in and have their own counters. They never infer a holdout result."""
import os

import pytest


@pytest.mark.skipif(os.getenv("PSX_REAL_DEVELOPMENT") != "1", reason="needs local allocation")
def test_real_artifacts_and_signed_splits():
    from psxv2.artifacts import REPORTS, read
    from psxv2.ledger import load_fold
    from psxv2.protocol import FOLDS, verify_local
    from psxv2.verify import development

    result = development()
    assert set(result["fold_sha256"]) == set(FOLDS)
    assert result["quarantine"]["real_intersections_verified"] is False
    observed = verify_local(read(REPORTS / "audit.json"))
    assert len(observed["intersections"]) == 6
    assert not any(observed["pooled_cross_fold_hits"].values())
    assert all(not any(hits.values()) for hits in observed["intersections"].values())
    with pytest.raises(ValueError):
        load_fold("held_out_test", purpose="audit")
    with pytest.raises(PermissionError):
        load_fold("calib", purpose="fit")


@pytest.mark.skipif(os.getenv("PSX_REAL_DEVELOPMENT") != "1", reason="needs local allocation")
def test_every_real_boundary_has_complete_gold_support():
    from psxv2.ledger import load_fold

    for fold, purpose in (("train", "fit"), ("val_fit", "stack"), ("val_select", "validation")):
        rows = load_fold(fold, purpose=purpose)
        attacked = [r for r in rows if r["g"] == "R" and r["y"]]
        assert attacked
        for r in attacked:
            a, b = r["span"]
            assert r["boundary"] and r["text"][a:b] == r["payload"]
            assert any(a < c < b for c in r["cuts"])
            assert r["text"] == "".join(
                r["text"][s:e] for s, e in zip([0, *r["cuts"]], [*r["cuts"], len(r["text"])],
                                              strict=True))
            assert len(r["provenance"]) == 2
            assert {p["id"] for p in r["provenance"]}.issubset(r["parents"])


@pytest.mark.skipif(os.getenv("PSX_REAL_COMPLETE") != "1", reason="needs completed study")
def test_actual_exposure_ledgers_and_closed_gate():
    from psxv2.artifacts import REPORTS, read
    from psxv2.freeze import selection
    from psxv2.protocol import verify_local
    from psxv2.results import load_thresholds
    from psxv2.risk import rank_budget
    result = verify_local(read(REPORTS / "integrity.json"))
    assert result["all_development_checks"] and result["protected_comparison"] == "UNVERIFIED"
    assert result["release"] is False
    for record in result["runs"].values():
        assert record["optimizer_replay_matches"] and not record["unmanifested_optimizer_exposures"]
        assert record["updates"] * 32 == record["optimizer_rows"]
        assert record["mine_queries"] and record["train_only_replays_selected"]
    frozen = selection()
    for by_group in load_thresholds(frozen).values():
        for tiers in by_group.values():
            for a, t in tiers.items():
                assert t.k == rank_budget(t.n, a, frozen["delta"] / frozen["cells"])
                if t.hex_value:
                    assert t.observed_above <= t.k and t.upper_at_k <= a
                    assert t.alerts(float.fromhex(t.hex_value)) is False
    gate = verify_local(read(REPORTS / "validation.json"))["gates"]
    assert gate["heldout_verified"] is gate["confirmatory_pass"] is gate["phase3_authorized"] is False


@pytest.mark.skipif(os.getenv("PSX_REAL_DEVELOPMENT") != "1", reason="needs real tokenizers")
def test_special_literals_do_not_set_routes():
    from psxv2.artifacts import model_root
    from psxv2.backbone import tokenizer
    from psxv2.ir import text_document
    from psxv2.windows import Encoder, Plan
    for name in ("modern", "base", "small", "distil"):
        enc = Encoder(tokenizer(model_root(name)))
        t = "First [CLS] word [PAD] another [MASK] and [SEP] finish."
        doc = text_document(t, "R")
        plan = Plan(doc, enc)
        assert enc.backend.reserved.isdisjoint(plan.tokens[0])
        assert plan.indirect and not Plan(text_document(t, "D"), enc).indirect
        assert plan.offsets[0][-1][1] == len(t)
