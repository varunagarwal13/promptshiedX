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
        assert record["mining_order_recomputed_from_saved_scores"] and record["step_summaries_match"]
        assert 0 < record["distinct_augmented_views"] < record["distinct_views"] <= record["optimizer_rows"]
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


def test_inconsistent_training_trace_is_rejected():
    from psxv2.verify import check_steps
    fit = {"base_lr": .5, "warmup_limit": 2}
    epoch = {"updates": 3, "examples": 96, "min_loss": 1., "max_loss": 3., "mean_loss": 2.,
             "max_gradient_norm": 1.}
    steps = [{"step": k, "lr_hex": lr.hex(), "loss_hex": float(k).hex(),
              "norm_hex": 1.0.hex(), "scale": 1.} for k, lr in enumerate((.25, .5, .25), start=1)]
    check_steps(steps, 1, 3, 3, fit, epoch)
    for change in ({"lr_hex": .1.hex()}, {"step": 4}, {"loss_hex": "inf"}, {"norm_hex": "nan"}):
        edited = [*steps[:2], {**steps[2], **change}]
        with pytest.raises(RuntimeError):
            check_steps(edited, 1, 3, 3, fit, epoch)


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
