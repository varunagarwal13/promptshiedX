"""Lock all methods and decision rules before calibration and new assessment."""
from __future__ import annotations

from psxv2.artifacts import REPORTS, canonical, sha, sha_path
from psxv2.freeze import method_id, selection
from psxv2.observations import REFERENCE
from psxv2.protocol import GROUPS, quarantine

from .base import OUT, check, config, lock_prerequisites, modules, receipts, save, signed
from .fit import FIT_MAPS, REPEAT_MAPS, bound_maps
from .fusion import LOCAL_ONLY, METHODS, SPEC, TARGETS
from .generate import PREDICTION_CODE
from .train import FIT, LOCK, check_fit

FROZEN = OUT / "freeze.json"
CODE = (*PREDICTION_CODE, "fusion", "fit", "freeze", "scored", "calibrate", "evaluate", "gate",
        "offline")


def binding():
    origin = lock_prerequisites()
    cfg = config()
    training = check_fit()
    fitted = bound_maps()
    policy = selection()
    sealed = quarantine()
    check(sealed["n_read"] == sealed["n_scored"] == 0 and not sealed["release"],
          "Quarantine drift")
    check(cfg["manifests"] == policy["manifests"] and cfg["tiers"] == policy["tiers"]
          and cfg["familywise_delta"] == policy["delta"] and cfg["cells"] == policy["cells"]
          and cfg["cells"] >= len(METHODS)*len(GROUPS)*len(cfg["tiers"])
          and training["training_role"] == "train" and fitted["fold"] == "val_fit",
          "Different data or risk allocation")
    audit = signed(REPORTS / "audit.json")
    check(audit["manifests"] == cfg["manifests"] and len(audit["intersections"]) == 6
          and all(not any(v.values()) for v in audit["intersections"].values())
          and not any(audit["pooled_cross_fold_hits"].values()), "Missing development audit")
    result = {"frozen": True, "study": cfg, "origin": origin, "manifests": cfg["manifests"],
              "code": modules(*CODE), "systems": list(METHODS), "primary": list(TARGETS),
              "weights": training["weights"]["3"], "local_uses_coefficients_of": LOCAL_ONLY,
              "inputs": receipts((FIT, LOCK, OUT / "training_repeat.json", FIT_MAPS, REPEAT_MAPS,
                                  SPEC, OUT / "SCORING.md", REPORTS / "audit.json",
                                  REPORTS / "selection.json", REPORTS / "calibration.json",
                                  REPORTS / "runs" / "modern" / "calibration_reference.json",
                                  REPORTS / "runs" / "modern" / "validation_reference.json")),
              "quarantine": sealed, "confirmatory": False, "release": False}
    digest = sha(canonical(result))
    result["method_sha256"] = {
        k: method_id(k, policy) if k in REFERENCE else sha(canonical([digest, k])) for k in METHODS}
    return result


def verify_frozen():
    current = signed(FROZEN)
    check(current == binding(), "Scoring or evaluation changed after freeze")
    return current


def run():
    check(not FROZEN.exists() and not (OUT / "thresholds.json").exists()
          and not (OUT / "validation.json").exists()
          and not any(p.name.startswith(("threshold_", "report_")) for p in
                      (OUT / "features").glob("*.json")), "Cannot reselect or pre-score")
    result = binding()
    print("score and decision freeze", save(FROZEN, result), len(result["systems"]))


if __name__ == "__main__":
    run()
