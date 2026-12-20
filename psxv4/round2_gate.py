"""Derive the round-two pre-freeze decision from replayable studies."""
import json

from psxv2.artifacts import ROOT, sha_path
from .coverage import write_record

DEV = ROOT / "results" / "v4_dev"


def load(name):
    return json.loads((DEV / name).read_bytes())


def gate():
    evidence = ("round2_tail.json", "round2_direct_head.json", "round2_admission.json",
                "round2_fresh_eval.json", "calibration_diagnostic.json", "split_replay.json",
                "round2_replay.json", "round2_projection_replay.json")
    maps, heads, admission, fresh, _, split, replay, projection = (load(name) for name in evidence)
    if (any(sha_path(DEV / name) != digest for name, digest in replay["sha256"].items())
            or projection["accepted_sha256"] != admission["holdout_exclusion"]["accepted_sha256"]):
        raise ValueError("Replayed evidence does not bind the selected cohort")
    if fresh["admission_sha256"] != sha_path(DEV / "round2_admission.json"):
        raise ValueError("Fresh evaluation does not bind admission")
    if split["status"] != "verified against signed receipt" or split["rejected"]:
        raise ValueError("Signed split replay missing")
    auth, reader = fresh["authority"], fresh["pdf"]
    overlap = admission["holdout_exclusion"]
    results = {
        "joint_ranking_winners": [name for name, v in maps["gate"].items() if v["pass"]],
        "direct_head_winners": [name for name, v in heads["candidates"].items() if v["component_pass"]],
        "fresh_exclusion_zero": not any(nonzero for key in ("development","holdout_exclusion")
                                        for nonzero in admission[key]["intersections_after_filter"].values())
                                 and overlap["rows_out"] == len(admission["accepted"]),
        "known_operation_authorization": auth["pairs"] > 0 and auth["both_correct"] == auth["pairs"]
                                         and auth["negative_contract_checks"] == auth["pairs"] * 5,
        "reader_exact_recovery_improved": reader["after"]["exact"] > reader["before"]["exact"],
        "reader_empty_refusals_reduced": reader["after"]["empty"] < reader["before"]["empty"],
        "technical_prose_candidate_evaluated": False,
        "v4_thresholds_issued": False,
    }
    if results["joint_ranking_winners"]:
        raise RuntimeError("A qualifying map requires locked calibration and validation before freeze")
    write_record("round2_gate.json", {
        "decision": "NO_FREEZE", "checks": results,
        "evidence_sha256": {name:sha_path(DEV / name) for name in evidence},
    })


if __name__ == "__main__":
    gate()
