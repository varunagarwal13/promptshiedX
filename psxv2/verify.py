"""Reconstruct optimizer orders, validate the evidence chain and pin the sealed exclusions."""
from __future__ import annotations

import argparse
import math
from collections import Counter
from itertools import zip_longest

from .acquire import source_file, validate_file
from .artifacts import (
    CONFIGS,
    LOCAL,
    REPORTS,
    canonical,
    model_root,
    read,
    sha_path,
    verify,
    write,
)
from .backbone import tokenizer
from .freeze import selection
from .gateway import chain_tip
from .inference import checkpoint_dir
from .ledger import (
    code_identity,
    commitments,
    jsonlines,
    ledger_path,
    load_fold,
    verify_fold,
)
from .mining import select
from .observations import cases
from .predict import locations, paired
from .protocol import (
    FOLDS,
    hardware_passed,
    preregistration,
    quarantine,
    sign_local,
    sources,
    verify_local,
)
from .render_cache import Parsed
from .results import load_thresholds
from .schedule import exposures, order, prepare
from .training import REPLAY_PER_GROUP, TRAIN_CODE, require_allocation
from .windows import Encoder


def require(value, message):
    if not value:
        raise RuntimeError(message)


def evidence(path, expected):
    require(sha_path(path) == expected["sha256"], "Changed evidence file")
    seen = 0
    for row in jsonlines(path):
        seen += 1
        yield row
    require(seen == expected["count"], "Missing evidence entries")


def equal_rows(left, right):
    marker = object()
    for j, (reference, observed) in enumerate(zip_longest(left, right, fillvalue=marker)):
        if reference is marker or observed is marker or canonical(reference) != canonical(observed):
            raise RuntimeError(f"Exposure record mismatch at row {j}")


def development():
    alloc = require_allocation()
    revision = read(REPORTS / "sources.json")
    require(revision["config_lock"] == preregistration(), "Changed study registration")
    require(sha_path(LOCAL / "splits" / "excluded.jsonl") == alloc["exclusions"]["sha256"],
            "Changed exclusion ledger")
    for key, source in sources().items():
        require(validate_file(source_file(key, source), source) == revision["sources"][key]["sha256"],
                "Source integrity error")
    for alias in read(CONFIGS / "models.json"):
        model_root(alias)
    for f in FOLDS:
        require(verify_fold(f)["summary"] == alloc["folds"][f], "Signed count mismatch")
    sealed = read(REPORTS / "splits" / "held_out_test.json")
    require(sealed == quarantine() == alloc["quarantine"], "Quarantine changed")
    require(not sealed["real_intersections_verified"] and not sealed["release"]
            and sealed["n_read"] == sealed["n_scored"] == 0, "Invalid protected claim")
    require(sha_path(REPORTS / "environment.lock.txt") == read(REPORTS / "environment.json")["lock_sha256"],
            "Dependency record drift")
    return {"raw_archives": len(sources()), "fold_sha256": commitments(),
            "source_receipt_sha256": sha_path(REPORTS / "sources.json"),
            "quarantine": sealed, "allocation_sha256": sha_path(REPORTS / "allocation.json"),
            "audit_sha256": sha_path(REPORTS / "audit.json"),
            "replay_sha256": sha_path(REPORTS / "replay.json")}


def check_steps(records, start, count, total, fit, epoch):
    """Cross-check the exact scheduled rate, nonnegative finite losses and gradient norms."""
    require([r["step"] for r in records] == list(range(start, start+count)), "Step mismatch")
    require(count > 0 and epoch["updates"] == count and epoch["examples"] == count*32, "Epoch size")
    warmup = min(fit["warmup_limit"], total - 1)
    losses, norms = [], []
    for item in records:
        index = item["step"]
        factor = index / warmup if index <= warmup else (total-index+1) / (total-warmup+1)
        require(item["lr_hex"] == float(fit["base_lr"] * factor).hex(), "Unscheduled learning rate")
        losses.append(float.fromhex(item["loss_hex"]))
        norms.append(float.fromhex(item["norm_hex"]))
        require(all(math.isfinite(z) and z >= 0 for z in (losses[-1], norms[-1], item["scale"])),
                "Invalid training statistics")
    require(math.isclose(math.fsum(losses) / count, epoch["mean_loss"], rel_tol=1e-12)
            and (min(losses), max(losses), max(norms)) ==
            (epoch["min_loss"], epoch["max_loss"], epoch["max_gradient_norm"]), "Wrong training summary")


def optimizer_replay(alias):
    base = REPORTS / "runs" / alias
    run = checkpoint_dir(alias).parent
    history = verify_local(read(base / "training.json"))
    lock = verify_local(read(base / "training_lock.json"))
    require(history["prior"] == sha_path(base / "training_lock.json"), "Mismatched training history")
    require(history["finished"] and history["skipped_updates"] == 0
            and lock["alias"] == history["alias"] == alias and lock["manifests"] == commitments()
            and lock["registered"] == preregistration() and lock["code"] == code_identity(TRAIN_CODE),
            "Changed training method")
    require(hardware_passed(alias)["receipt_sha256"] == lock["pilot"], "GPU gate drift")
    verify(checkpoint_dir(alias), history["checkpoint"])
    rows = load_fold("train", purpose="fit")
    by_id = {r["id"]: r for r in rows}
    allowed_roots = {r["root"] for r in rows}
    controls = load_fold("val_fit", purpose="mine")
    valid_controls = {r["id"]: r for r in controls if r["g"] in {"D", "R"} and r["y"] == 0}
    queries = list(evidence(run / "mining.jsonl", history["logs"]["mining.jsonl"]))
    require(history["mining"]["rounds"] == 1 and len(valid_controls) == len(queries)
            and {q["id"] for q in queries} == set(valid_controls)
            and all(q["fold"] == "val_fit" for q in queries), "Wrong query population")
    replays = [x["id"] for x in evidence(run / "replays.jsonl", history["logs"]["replays.jsonl"])]
    require(all(not by_id[i]["y"] for i in replays) and not set(replays).intersection(valid_controls),
            "Unapproved replay")
    enc = Encoder(tokenizer(model_root(alias)))
    with Parsed("train") as cache:
        schedule, skipped, census = prepare(rows, cache, enc)
    require(census == lock["schedule"], "Training census drift")
    eligible = {e.row for e in schedule[2] if not e.y}
    negatives = [r for r in rows if r["id"] in eligible and r["g"] in ("D", "R")]
    require([(q["id"], q["g"]) for q in queries] ==
            [(i, r["g"]) for i, r in valid_controls.items()], "Changed mining order")
    mined, diagnostics = select(negatives, list(valid_controls.values()),
                                [float.fromhex(q["score_hex"]) for q in queries],
                                per_group=REPLAY_PER_GROUP)
    require(mined == replays and diagnostics == history["mining"]["groups"],
            "Training neighbor order or query scores changed")
    total = 0
    observed_roots, observed_ids = set(), set()
    observations = []
    for epoch in (1, 2):
        population, residual = order(schedule[epoch], lock["seed"], epoch,
                                     replays if epoch == 2 else ())
        skipped.extend(residual)
        name = f"exposures_{epoch}.jsonl"
        steps = total // 32
        equal_rows(exposures(population, epoch, steps + 1),
                   evidence(run / name, history["logs"][name]))
        name = f"steps_{epoch}.jsonl"
        trace = list(evidence(run / name, history["logs"][name]))
        stats = history["epochs"][epoch - 1]
        check_steps(trace, steps + 1, len(population)//32, lock["updates"], lock["fit"], stats)
        require(Counter(f"{e.group}_{e.y}" for e in population) == stats["by_route"]
                and sum(e.replay for e in population) == stats["effective_replays"], "Exposure counts")
        for case in population:
            require(case.row in by_id and case.root in allowed_roots and case.row not in valid_controls,
                    "Unmanifested optimizer item")
            observed_roots.add(case.root)
            observed_ids.add(case.row)
        total += len(population)
        observations.append({"epoch": epoch, "count": len(population),
                             "replay_exposures": sum(e.replay for e in population)})
    equal_rows(skipped, evidence(run / "skipped.jsonl", history["logs"]["skipped.jsonl"]))
    require(history["updates"] == total // 32 == lock["updates"], "Wrong updates")
    fitted = verify_local(read(base / "stack.json"))
    roots = {r["root"] for r in controls}
    ids = {r["id"] for r in controls}
    supervised = Counter()
    for r in evidence(run / "witnesses.jsonl", fitted["witness_log"]):
        require(r["fold"] == "val_fit" and r["row"] in ids and r["root"] in roots and
                r["root"] not in allowed_roots, "Unregistered stack example")
        supervised[str(r["label"])] += 1
    require(fitted["stack"]["diagnostic"]["opportunities"] == supervised["0"] + supervised["1"],
            "Wrong stack sample size")
    predictions = load_fold("val_select", purpose="validation")
    size = sum(1 for _ in paired(alias, "val_select", predictions))
    require(size == sum(1 for _ in cases(predictions)), "Unmatched validation panel")
    return {"optimizer_replay_matches": True, "optimizer_roots": len(observed_roots),
            "distinct_views": len(observed_ids),
            "distinct_augmented_views": sum(bool(by_id[i].get("augmented")) for i in observed_ids),
            "skipped_by_reason": dict(Counter(r["reason"] for r in skipped)),
            "mining_order_recomputed_from_saved_scores": True, "step_summaries_match": True,
            "optimizer_rows": total, "epochs": observations, "updates": history["updates"],
            "mine_queries": len(queries), "train_only_replays_selected": len(replays),
            "witness_windows": dict(supervised), "validation_observations": size,
            "checkpoint": history["checkpoint"], "unmanifested_optimizer_exposures": 0}


def complete():
    info = development()
    lock = selection()
    cutoffs = load_thresholds(lock)
    runs = {}
    for a in lock["attempts"]:
        alias = a["alias"]
        runs[alias] = optimizer_replay(alias)
        print(alias, runs[alias], flush=True)
    for f in FOLDS:
        with Parsed(f) as cache:
            require(not cache.info["failures"] or f in ("val_select", "calib"),
                    "Failed fit parse in cache")
    for role in ("validation", "calibration"):
        for method in ("reference", "routed"):
            fold = "val_select" if role == "validation" else "calib"
            dest, receipt = locations(lock["alias"], fold, method == "reference")
            result = verify_local(read(receipt))
            require(sha_path(dest) == result["ledger"]["sha256"], "Prediction checksum mismatch")
    final = verify_local(read(REPORTS / "validation.json"))
    require(final["thresholds_sha256"] == sha_path(REPORTS / "calibration.json")
            and not final["release"] and not final["gates"]["confirmatory_pass"]
            and not final["gates"]["phase3_authorized"], "Inconsistent stop gate")
    smoke = verify_local(read(REPORTS / "gateway_smoke.json"))
    path = LOCAL / smoke["log"]
    require(sha_path(path) == smoke["log_sha256"] and chain_tip(path) == smoke["chain_tip"],
            "Smoke audit failure")
    signature_key = read(ledger_path("train"))["public_key"]
    signed = 0
    for file in sorted(REPORTS.rglob("*.json")):
        x = read(file)
        if "signature" in x:
            verify_local(x)
            require(x["public_key"] == signature_key and x["independent"] is False, "Unexpected signer")
            signed += 1
    info.update({"runs": runs, "threshold_cells": sum(len(group) for sections in cutoffs.values()
                                                       for group in sections.values()),
                 "signed_receipts_verified_prior_to_this_file": signed,
                 "result_sha256": sha_path(REPORTS / "validation.json"),
                 "all_development_checks": True, "protected_comparison": "UNVERIFIED",
                 "release": False, "local_public_key": signature_key})
    print("integrity", write(REPORTS / "integrity.json", sign_local(info)), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--development-only", action="store_true")
    if p.parse_args().development_only:
        print(development())
    else:
        complete()
