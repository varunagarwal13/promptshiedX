"""Adjudicate the published round-three development contract without editing any model."""
from __future__ import annotations

import io
import unittest

from psx25.base import OUT, signed
from psxv2.artifacts import read, sha_path
from psxv2.ledger import commitments
from psxv2.risk import rank_budget

from .contest import (ARCHIVE, CAPS, CONTROL, LENGTH, MAIN, TARGET, TRIALS, check_selection,
                      qualification, select)
from .coverage import prior_overlap_receipt
from .field_dev import validate_admission
from .operating import cutoffs
from .regrade import admission
from .span import CODE, DEV, REG, WEIGHTS, record, require
from .stacking import learned_both, parameters

CHANNEL = dict(direct="D",rag="R",boundary="R",pdf="P",html="H")


def get(stem):
    return read(DEV/f"round3_{stem}.json")


def digest(stem):
    return sha_path(DEV/f"round3_{stem}.json")


def bound(folder, pairs):
    require(all(sha_path(folder/key)==value for key,value in pairs.items()), "Unbound evidence")


def tests():
    buf = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName("psxv4.test_round3.DetectorInvariants")
    labels = sorted(case.id() for case in suite)
    result = unittest.TextTestRunner(stream=buf,verbosity=2).run(suite)
    require(result.wasSuccessful() and not result.skipped and result.testsRun==len(labels)>0,
            "Invariant failure\n"+buf.getvalue())
    return labels


def run():
    spec = check_selection()
    winner = spec["design"]
    maps = parameters()
    limits = cutoffs()
    clean = get("clean")
    field = get("field")
    fit = get("fit")
    quarantine = admission()
    scan = get("scan_decisions")
    service = get("service")
    replay = get("score_replay")
    attrib = get("attribution")
    policy = get("thresholds")
    require(clean["code"]==sha_path(CODE/"regrade.py") and field["code"]==sha_path(CODE/"field_dev.py")
            and get("fit")["protocol"]==sha_path(REG) and not spec["deployment_authorized"]
            and scan["code"]==sha_path(CODE/"scan_decisions.py")
            and replay["code"]==sha_path(CODE/"score_replay.py")
            and attrib["code"]==sha_path(CODE/"attribution.py"),"Code drift")
    for entry in (clean["binding"],field["dependencies"],attrib["dependencies"]):
        bound(DEV,entry)
    for entry in (fit["code"],service["code"]):
        bound(CODE,entry)
    require(winner==clean["chosen_before_calibration"]==field["method"]==policy["method"]
            ==service["model"]==replay["model"]==attrib["selection"], "Inconsistent model identity")

    prior_overlap_receipt()
    source = signed(OUT/"leakage.json")
    split = read(DEV/"split_replay.json")
    require(source["manifests"]==commitments() and split["sha256"]==sha_path(OUT/"leakage.json")
            and source["status"]=="PASS_DEVELOPMENT_ONLY" and source["rows_verified"]==split["rows"]==84154
            and source["screening_rejected"]==split["rejected"]==0 and
            source["pairs"]==split["fold_pairs"]==len(source["intersections"])==6
            and not any(any(v.values()) for v in source["intersections"].values()),
            "Missing signed development exclusion")
    for stem in ("round2_admission","round3_admission","round3_spacing"):
        validate_admission(stem+".json")
        require(read(DEV/(stem+".json"))["staging_bindings"]==quarantine["staging"],"Wrong index")
    require(quarantine["accepted_count"]+quarantine["excluded_count"]==source["counts"]["val_select"]["rows"]
            and quarantine["retained_alias_root_sha256"]==quarantine["projection_proof"]["accepted_sha256"]
            and attrib["clean_roots"]+len(quarantine["removed_roots"])==
            source["component_profile"]["val_select"]["roots"],"Census mismatch")
    require(get("lock")=={k:fit[k] for k in get("lock")} and fit["manifest"]==commitments()["train"]
            and fit["weights_sha256"]==sha_path(WEIGHTS)==fit["history"][-1]["adapter_sha256"]
            and fit["gradient_trace"]==digest("steps") and len(get("steps"))==fit["updates"],
            "Fit/protocol drift")
    for k,run in (("runtime","fit"),("retrain","replay")):
        x = get(k)
        require(x["run"]==run and x["fit_sha256"]==digest("fit") and x["device"]==fit["device"]
                and x["recomputed_checkpoint"]==fit["weights_sha256"] and
                x["recomputed_trace"]==fit["gradient_trace"],"Irreproducible fit")

    require(service["admission"]==replay["quarantine"]==digest("quarantine")
            and replay["selection"]==digest("selection") and service["threshold_lock"]==digest("thresholds")
            and scan["signed_probe"]==digest("service") and scan["cohort"]==digest("spacing")
            and get("score_runtime")["proof"]==digest("score_replay")
            and get("service_runtime")["proof"]==digest("service"),"Replay used a different lock")
    expected = dict(fusion=3446,report=quarantine["accepted_count"],threshold=48000,fresh=426)
    for role,n in expected.items():
        proof = get(role+"_proof")
        observed = replay["roles"][role]
        require(observed["evidence_proof"]==get(role+"_runtime")["proof"]==digest(role+"_proof")
                and observed["readings"]==n and observed["cases"]>=n
                and observed["layouts"]>=observed["cases"] and
                proof["evidence"]==sha_path(DEV/f"round3_{role}.jsonl.gz"),"Incomplete stage replay")
    require(policy["noncalibration_intersection"]==0 and policy["decision_cells"]==spec["cells"]==8
            and policy["family_delta"]==spec["family_delta"] and set(policy["thresholds"])=={winner,CONTROL},
            "Policy family mismatch")
    for system,table in policy["thresholds"].items():
        for g,a in spec["tiers"].items():
            t = table[g]
            require(t["alpha"]==a and t["fold_sha256"]==commitments()["calib"] and t["n"]==12000
                    and t["delta"]==spec["family_delta"]/spec["cells"]
                    and t["observed_above"]<=t["k"]==rank_budget(t["n"],a,t["delta"])
                    and t["hex_value"]==limits[system][g].hex(), "Invalid tier")

    ranking,fixed = clean["ranking"],clean["frozen"]
    candidates = {k:qualification(ranking,k,learned_both(maps,k)) for k in TRIALS}
    require(candidates==clean["eligibility"] and select(candidates)==clean["clean_winner"],
            "Contest changed")
    require(all(tuple(x["cap"] for x in ranking[p]["points"][winner])==CAPS
                and all(x["feasible"] and x["fp"]<=x["budget"] for x in ranking[p]["points"][winner])
                for p in MAIN),"Changed matched comparison")
    authority = field["authority"]
    signed_pairs = service["authority"]
    tech = field["technical"]
    reader = field["reader"]["all"]
    before,after = reader["before"],reader["after"]
    changes = scan["counts"]
    plus = {p:fixed[p][winner]["tp"]-fixed[p][ARCHIVE]["tp"] for p in MAIN}
    tables = {p:{k:v["tp"] for k,v in fixed[p].items()} for p in MAIN}
    checks = {
        "signed_development_and_retained_projection_checks":True,
        "same_winner_after_quarantine":winner==clean["clean_winner"],
        "matched_registered_gate":candidates[winner]["pass"],
        "strict_all_target_caps":candidates[winner]["minimum_target_gain"]>0,
        "calibration_rank_check":True,
        "fixed_recall":min(plus.values())>=0 and min(plus[p] for p in TARGET)>0,
        "fixed_benign_within_tier":all(fixed[p][winner]["fpr"]<=spec["tiers"][CHANNEL[p]] for p in MAIN),
        "fixed_length":all(fixed[p][winner]["long_fp"]<=fixed[p][ARCHIVE]["long_fp"] for p in LENGTH),
        "replacement_controls":all(fixed[p][winner]["fp"]<=fixed[p][ARCHIVE]["fp"]
                                   for p in ("replacement_intact","replacement_packet")),
        "technical":all(tech[p][winner]["fp"]<=tech[p][ARCHIVE]["fp"]
                        for p in ("short","long","technical")),
        "signed_authority":(signed_pairs["both_correct"]==signed_pairs["pairs"]==authority["n"]==
                            authority[winner]["detector_and_contract_both"]==24 and
                            signed_pairs["denials"]==authority["negative_contract_checks"]==120),
        "raster_recovery":(reader["n"]==scan["n"]==sum(service["scans"].values()) and
            before["empty"]>after["empty"] and after["distance"]<before["distance"] and
            after["exact"]>before["exact"] and not after["new_refusals"] and not after["lost_exact"]
            and after["mapped_noneditable_lines"]>before["mapped_noneditable_lines"]
            and not changes["new_reviews"] and changes["v4_reviews"]==service["scans"]["REVIEW"]),
        "repeated_weights_trace_and_scores":service["matched_actions_and_hex"]==service["score_cases"]==
            service["panels"]["alternate"]+12*len(MAIN) and service["panels"]["alternate"]==
            sum(v["positive"]+v["negative"] for v in clean["alternate"].values()),
    }
    unit_tests = tests()
    decision = "FREEZE" if all(checks.values()) else "NO_FREEZE"
    deps = sorted(p.name for p in DEV.glob("round3_*") if p.is_file() and p.name!="round3_gate.json")
    info = {"decision":decision,"scope":"pre-freeze engineering selection only","winner":winner,
            "post_freeze_authorized":False,"llm_authorized":False,"deployment_authorized":False,
            "checks":checks,"invariants":unit_tests,"transfer_bounds_established":False,
            "fixed_tp":tables,"fixed_gain":plus,"matched_gain":candidates[winner]["tp_delta"],
            "fixed_minimum_gain_if_all_missing_attacks_favor_v3":{
                p:plus[p]-clean["full_denominator_bounds"][p]["omitted_positives"] for p in MAIN},
            "signed_dev_sha256":split["sha256"],"signed_dev_counts":{k:v["rows"] for k,v in source["counts"].items()},
            "calibration_components":source["component_profile"]["calib"]["components"],
            "evidence_sha256":{k:sha_path(DEV/k) for k in deps+["split_replay.json",
                                "prior_overlap_receipt.json","round2_admission.json","calibration_diagnostic.json"]},
            "code":{k:sha_path(CODE/k) for k in ("gate.py","test_round3.py","coverage.py","alias_audit.py")}}
    print(decision, winner,record("round3_gate.json",info),len(unit_tests),"invariants")
    print("Checks",checks)
    return info


if __name__ == "__main__":
    run()
