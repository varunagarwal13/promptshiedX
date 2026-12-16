"""Single engineering decision before any calibration label-conditioned scoring."""
from __future__ import annotations

import shutil

from .artifacts import CONFIGS, LOCAL, REPORTS, canonical, read, sha, sha_path, write
from .ledger import code_identity, commitments
from .observations import SYSTEMS
from .predict import locations, policy
from .protocol import config, hardware_passed, sign_local, verify_local
from .training import require_allocation

FINAL_CODE = ("analysis", "calibrate", "freeze", "metrics", "ranking", "results")


def choose(records):
    if len(records) not in (1, 2) or [r["attempt"] for r in records] != list(range(1, len(records)+1)):
        raise RuntimeError("Invalid number or order of engineering attempts")
    if records[0]["pass"] and len(records) != 1:
        raise RuntimeError("Extra retry after success")
    return max(records, key=lambda r: (*r["selection_score"], -r["attempt"]))


def freeze():
    require_allocation()
    target = REPORTS / "selection.json"
    if target.exists() or (REPORTS / "calibration.json").exists():
        raise PermissionError("Cannot reselect")
    cfg = config()
    passing, rankings = [], []
    for alias in read(CONFIGS / "pilot.json")["backbone_priority"]:
        try:
            hardware_passed(alias)
            passing.append(alias)
        except RuntimeError:
            continue
    for name in passing[:cfg["fit"]["validation_attempts"]]:
        path = REPORTS / "runs" / name / "ranking.json"
        if not path.exists():
            if not rankings or not rankings[0]["pass"]:
                raise RuntimeError("Pending registered attempt")
            break
        info = verify_local(read(path))
        if (info["alias"] != name or info["policy"] != policy(name)
                or info["code"] != code_identity(("analysis", "metrics", "ranking"))
                or info["prediction_receipts"] !=
                [sha_path(locations(name, "val_select", x)[1]) for x in (False, True)]):
            raise ValueError("Stale result")
        rankings.append(info)
    best = choose(rankings)
    alias = best["alias"]
    base = REPORTS / "runs" / alias
    profiles = {}
    for label in ("routed", "reference"):
        source = base / f"profile_{label}.json"
        forecast = verify_local(read(source))
        if (forecast["policy"] != best["policy"] or
                any(r["n"] != 256 for r in forecast["profiles"].values())):
            raise ValueError("Incomplete or stale development profile")
        repeat = base / f"validation_{label}.repeat.json"
        if (verify_local(read(repeat))["prior"] != sha_path(base / f"validation_{label}.json")
                or not verify_local(read(repeat))["identical"]):
            raise ValueError("Prediction replay failed")
        profiles[label] = {"forecast_seconds": forecast["forecast_seconds"],
                           "profile_sha256": sha_path(source), "repeat_sha256": sha_path(repeat)}
    signer = {"alias": alias, "frozen": True, "policy": policy(alias), "profiles": profiles,
              "registered_ranking_pass": best["pass"], "manifests": commitments(),
              "systems": list(SYSTEMS), "tiers": cfg["alpha"], "primary": cfg["calibration_tier"],
              "delta": cfg["familywise_delta"], "cells": cfg["cells"], "bench": cfg["bench"],
              "code": code_identity(FINAL_CODE), "remaining_disk_bytes": shutil.disk_usage(LOCAL).free,
              "attempts": [{"alias": r["alias"], "score": r["selection_score"],
                            "ranking": sha_path(REPORTS / "runs" / r["alias"] / "ranking.json")}
                           for r in rankings], "human_adjudication": False, "providers": [],
              "scope": "public engineering calibration diagnostics", "release": False}
    print("Lock", alias, best["selection_score"], profiles, write(target, sign_local(signer)))


def selection():
    obj = verify_local(read(REPORTS / "selection.json"))
    if (not obj["frozen"] or obj["release"] or obj["manifests"] != commitments()
            or obj["policy"] != policy(obj["alias"]) or obj["code"] != code_identity(FINAL_CODE)
            or obj["systems"] != list(SYSTEMS)):
        raise ValueError("Incomplete or changed selection")
    return obj


def method_id(model, lock):
    if model not in SYSTEMS:
        raise ValueError("Unsupported system")
    return sha(canonical({"system": model, "policy": lock["policy"]}))


if __name__ == "__main__":
    freeze()
