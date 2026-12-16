"""Pre-fit replay of admitted training tensors without optimizer or model execution."""
from __future__ import annotations

import time

from .artifacts import CONFIGS, REPORTS, canonical, model_root, read, sha, write
from .backbone import tokenizer
from .ledger import commitments, load_fold
from .protocol import config, hardware_passed, sign_local
from .render_cache import Parsed
from .schedule import order, prepare
from .training import REPLAY_PER_GROUP
from .windows import Encoder


def estimate():
    if (REPORTS / "selection.json").exists():
        raise PermissionError("Pre-fit only")
    cfg = config()
    targets = []
    for name in read(CONFIGS / "pilot.json")["backbone_priority"]:
        try:
            pilot = hardware_passed(name)
            targets.append((name, pilot))
        except RuntimeError:
            continue
    if not targets:
        raise RuntimeError("No feasible GPU fit")
    train = load_fold("train", purpose="fit")
    observed = {}
    for alias, pilot in targets:
        t0 = time.perf_counter()
        with Parsed("train") as cache:
            plan, skipped, counts = prepare(train, cache, Encoder(tokenizer(model_root(alias))))
        n = pilot["effective_batch"]
        first_step_count = len(plan[1]) // n
        second_step_count = (len(plan[2]) + 2 * REPLAY_PER_GROUP) // n
        first_epoch, tail = order(plan[1], cfg["seed"], 1)
        updates = first_step_count + second_step_count
        valid = [r["id"] for r in train if r["g"] == "R" and r["y"]]
        at_seam = {e.row for e in plan[2] if e.family == "boundary" and e.y and e.group == "R"}
        summary = {"alias": alias, "pilot": pilot["receipt_sha256"], "effective_batch": n,
                   "preparation_seconds": time.perf_counter() - t0,
                   "eligible_views": counts, "no_complete_window": len(skipped),
                   "epoch1_drop_last": len(tail),
                   "epoch1_exposure_sha256": sha(canonical([e.record() for e in first_epoch])),
                   "registered_rag_boundary_attacks": len(valid),
                   "whole_joint_witness_available": len(at_seam),
                   "expected_optimizer_steps": updates, "expected_exposures": updates * n,
                   "seconds_slowest_block_plus_25pct": updates*n*1.25/min(pilot["block_rates"]),
                   "assumption": "padded sequences at slowest synthetic throughput, excluding audit and scoring"}
        observed[alias] = summary
        print(alias, summary, flush=True)
    report = {"calibration_scored": False, "model_forward_calls": 0,
              "manifests": commitments(), "plans": observed}
    print(write(REPORTS / "fit_budget.json", sign_local(report)))


if __name__ == "__main__":
    estimate()
