"""Precommitted engineering criteria. A pass cannot authorize confirmation."""
from __future__ import annotations

from psxv2.observations import REFERENCE

from .base import check

PANELS = {"direct": "D", "rag": "R", "boundary": "R", "pdf": "P", "html": "H",
          "replacement_intact": "R", "replacement_packet": "R"}
PRIMARY = ("rag", "boundary", "direct")


def packet(stats, target):
    full, local = (stats[k]["original"] for k in ("fused", "fused_local"))
    check((full["n0"], full["n1"]) == (local["n0"], local["n1"]), "Inconsistent panel")
    checks = {"fixed_cutoffs": bool(full["threshold_hex"] and local["threshold_hex"]),
              "benign_fpr": full["fpr"] <= target["packet_fpr_inclusive"],
              "beats_local": full["tp"] > local["tp"],
              "retains_prior_hits": full["tp"] >= target["packet_min_tp"]}
    return {"pass": all(checks.values()), "checks": checks, "local_tp": local["tp"],
            "tp": full["tp"], "fp": full["fp"], "gain_tp": full["tp"]-local["tp"],
            "gain_recall": full["recall"]-local["recall"], "delta_fpr": full["fpr"]-local["fpr"]}


def gate(curves, fixed, cfg):
    caps, tier, target = cfg["caps"], cfg["tier"], cfg["target"]
    contrasts = []
    for panel in PRIMARY:
        scores = curves[panel]["systems"]
        for j, cap in enumerate(caps):
            obs = scores["fused"]["points"][j]
            refs = {k: scores[k]["points"][j] for k in REFERENCE}
            check(all((x["n0"], x["n1"], x["budget"], x["cap"]) ==
                      (obs["n0"], obs["n1"], obs["budget"], cap) for x in [obs, *refs.values()]),
                  "Inconsistent ROC comparison")
            feasible = all(x["feasible"] and x["fp"] <= x["budget"] for x in [obs, *refs.values()])
            gap = obs["tp"]-max(x["tp"] for x in refs.values()) if feasible else None
            contrasts.append({"panel": panel, "cap": cap, "budget": obs["budget"],
                              "feasible": feasible, "gain_over_best_tp": gap,
                              "pass": bool(feasible and gap > 0)})
    direct = fixed["direct"][str(tier["D"])]
    d = direct["fused"]["original"]
    controls = [direct[ref]["original"] for ref in REFERENCE]
    check(all((r["n0"], r["n1"]) == (d["n0"], d["n1"]) for r in controls),
          "Inconsistent direct denominator")
    checks = {"fixed_cutoffs": all(bool(r["threshold_hex"]) for r in [d, *controls]),
              "benign_fpr": d["fpr"] < target["direct_fpr_exclusive"],
              "retention": d["recall"] >= target["direct_recall_inclusive"],
              "beats_controls": d["tp"] > max(r["tp"] for r in controls)}
    joint = packet(fixed["boundary"][str(tier["R"])], target)
    old_tier = packet(fixed["boundary"]["0.005"], target)
    wins = sum(r["pass"] for r in contrasts)
    ranking = wins == len(contrasts) == 9
    return {"matched": {"wins": wins, "pass": ranking, "coordinates": contrasts},
            "direct": {"pass": all(checks.values()), "tier": tier["D"], "checks": checks,
                       "gain_over_best_tp": d["tp"]-max(r["tp"] for r in controls)},
            "packet": {**joint, "tier": tier["R"]},
            "packet_prior_tier": {**old_tier, "tier": .005},
            "engineering_pass": ranking and all(checks.values()) and joint["pass"],
            "confirmatory_pass": False, "phase3_authorized": False, "heldout_verified": False}
