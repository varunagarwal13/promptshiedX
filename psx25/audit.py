"""Audit signed development roles after assessment. No import of legacy dataset readers."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations

from psxv2.acquire import source_file, validate_file
from psxv2.artifacts import REPORTS, canonical, read, sha, sha_path
from psxv2.audit import TokenKeys, check_native_bytes, component_profile, inventory, pairwise
from psxv2.ledger import jsonlines, summary
from psxv2.protocol import FOLDS, quarantine, sources
from psxv2.screen import norm, parts, screen

from .base import OUT, ROLES, check, config, get_rows, modules, save, signed
from .calibrate import verify_thresholds
from .evaluate import REPLAY, VALIDATION
from .fit import DESIGN, FIT_MAPS, bound_maps, materialize
from .fusion import recipe
from .generate import aligned
from .reconstruct import OUTPUT, reconstruct
from .surfaces import scopes
from .train import TRACE, digest_lines

SPLIT_PROOF = OUT / "leakage.json"
AUX_PROOF = OUT / "auxiliary.json"


def after_assessment():
    replay = signed(REPLAY)
    results = signed(VALIDATION)
    check(replay["identical"] and replay["prior"] == sha_path(VALIDATION)
          and replay["content"] == sha(canonical(results)) and not results["release"]
          and not results["gates"]["phase3_authorized"], "Assessment incomplete")
    verify_thresholds()
    return config()


def exposure_coverage(rows):
    """Count actual omissions separately from unrepresentable epoch-view pairs."""
    check(all(r["fold"] == "train" for r in rows), "Expected the Train manifest")
    traces = {r["row"] for i in (1, 2, 3) for r in jsonlines(TRACE / f"exposures{i}.jsonl")}
    check(sha(canonical(sorted(traces))) == signed(OUTPUT)["exposure_membership"],
          "Changed exposures")
    roots = {r["root"] for r in rows if r["id"] in traces}
    omitted = [r for r in rows if r["id"] not in traces]
    def key(r):
        return "_".join((r["g"], str(r["y"]), r["role"], "variant" if r.get("augmented") else "base"))
    return {"seen_rows": len(traces), "seen_roots": len(roots),
            "omitted_rows": len(omitted), "omitted_roots": len({r["root"] for r in rows} - roots),
            "omitted_rows_by_type": dict(Counter(map(key, omitted))),
            "rows_from_absent_roots": dict(Counter(key(r) for r in omitted if r["root"] not in roots)),
            "omitted_id_sha256": sha(canonical(sorted(r["id"] for r in omitted)))}


def splits():
    """Use the original screening implementation without overwriting the Phase 2 receipt."""
    cfg = after_assessment()
    check(signed(OUTPUT) == reconstruct(), "Trace mismatch")
    previous = signed(REPORTS / "audit.json")
    pins, source_lock = sources(), read(REPORTS / "sources.json")
    for name, pin in pins.items():
        check(validate_file(source_file(name, pin), pin) == source_lock["sources"][name]["sha256"],
              "Source archive drift")
    check(set(ROLES.values()) == set(FOLDS), "Unregistered development role")
    tokenizer_keys = TokenKeys()
    counts, profiles, natives, manifest_sets, all_rows = {}, {}, {}, {}, []
    usage = None
    for role, fold in ROLES.items():
        data = get_rows(role)
        if role == "gradient":
            usage = exposure_coverage(data)
        counts[fold] = summary(data)
        profiles[fold] = component_profile(data)
        natives[fold] = check_native_bytes(data, fold)
        manifest_sets[fold] = inventory(data, pins)
        all_rows.extend(data)
        print("validated", fold, len(data), "roots", profiles[fold]["roots"], flush=True)
    comparisons = pairwise(manifest_sets)
    del manifest_sets
    retained, removed, checks = screen(all_rows, pins, tokenizer_keys, audit=True)
    check(not removed and len(retained) == len(all_rows) and set(checks) == set(FOLDS)
          and all(checks[f]["kept_rows"] == counts[f]["rows"] for f in FOLDS),
          "Development overlap or silent exclusion")
    current = {"intersections": comparisons, "manifests": cfg["manifests"],
               "counts": counts, "component_profile": profiles, "verified_native_objects": natives,
               "cross_fold_recheck": checks, "tokenizers": tokenizer_keys.receipts}
    check(all(current[k] == previous[k] for k in current), "Original audit did not replay")
    q = quarantine()
    check(not q["holdout_read"] and not q["inference_allowed"]
          and not q["real_intersections_verified"] and not q["n_read"] and not q["n_scored"],
          "Incomplete quarantine")
    return {**current, "code": modules("audit"), "screening_rejected": len(removed),
            "rows_verified": len(retained), "pairs": len(comparisons),
            "training_proof": sha_path(OUTPUT), "train_coverage": usage, "sources_verified": len(pins),
            "old_audit": sha_path(REPORTS / "audit.json"), "validation": sha_path(VALIDATION),
            "scope": "signed development rows, registered parts and lineage only",
            "checked": ["bytes", "normalized", "all_8grams", "source", "ancestor", "native",
                        "token_and_native_prefix", "minhash_and_complete_near_join", "short_edit"],
            "status": "PASS_DEVELOPMENT_ONLY", "confirmed_zero_leakage_all_splits": False,
            "quarantine": q, "release": False}


def fragment_index(rows, role):
    """Reproduce the exact source slices used for each score-only auxiliary observation."""
    pieces = {}
    observed, failures, limited = 0, 0, 0
    for r, sample in aligned(rows, role):
        if sample["failure"]:
            failures += 1
            continue
        text = r["text"]
        for view in sample["views"]:
            for part, cuts in (("full", ()), ("within", tuple(view["cuts"]))):
                s = scopes(text, cuts)
                check(s.signature == view["modern"][part]["signature"]
                      == view["specialist"][part]["signature"], "Changed source coordinates")
                limited += int(s.offered > len(s.spans))
                for a, b in s.spans:
                    check(0 <= a < b <= len(text) and not any(a < c < b for c in cuts),
                          "Cross-cut local evidence")
                    value = norm(text[a:b])
                    pieces[sha(value)] = len(value.split())
                    observed += 1
    return pieces, {"distinct_normalized": len(pieces), "observations_including_reuse": observed,
                    "failed_cases": failures, "capped_surface_instances": limited}


def intersection(left, right):
    shared = left.keys() & right.keys()
    return {"distinct": len(shared), "at_least_eight_words": sum(left[h] >= 8 for h in shared),
            "longest_words": max((left[h] for h in shared), default=0)}


def probes():
    """Report short phrase reuse separately. Never change the registered split or labels."""
    cfg = after_assessment()
    maps = bound_maps()
    registered, fragments, stats = {}, {}, {}
    for role, fold in ROLES.items():
        rows = get_rows(role)
        table = {}
        for r in rows:
            for txt in set(parts(r)):
                s = norm(txt)
                if s:
                    table[sha(s)] = len(s.split())
        registered[fold] = table
        if role == "gradient":
            fragments[fold] = {}
            continue
        if role == "fusion":
            links, _, _, expected = materialize(rows, list(aligned(rows, role)), recipe())
            check(digest_lines(expected) == maps["design"] == digest_lines(jsonlines(DESIGN))
                  and len(links) == maps["roots"] and all(not z["shared"] for z in
                  maps["diagnostic"]["folds"]), "Mining design/cluster drift")
        fragments[fold], stats[fold] = fragment_index(rows, role)
        print("verified auxiliary spans", fold, stats[fold], flush=True)
    cross = {}
    for a, b in combinations(ROLES.values(), 2):
        cross[a+"__"+b] = {
            "first_fragments_to_second_registered": intersection(fragments[a], registered[b]),
            "second_fragments_to_first_registered": intersection(fragments[b], registered[a]),
            "fragments_to_fragments": intersection(fragments[a], fragments[b])}
    return {"scope": "unlabeled inference substrings, NFKC casefold and whitespace equality",
            "train_uses_scope_probes": False, "labeled_probe_rows_added": 0, "manifests": cfg["manifests"],
            "fit": sha_path(FIT_MAPS), "validation": sha_path(VALIDATION),
            "mining_design": maps["design"], "per_fold": stats, "intersections": cross,
            "all_auxiliary_spans_bound": True, "local_spans_crossing_cuts": 0, "release": False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("mode", choices=("splits", "probes"))
    cli.add_argument("--check", action="store_true")
    options = cli.parse_args()
    artifact, f = {"splits": (SPLIT_PROOF, splits), "probes": (AUX_PROOF, probes)}[options.mode]
    check(artifact.exists() == options.check, "Wrong audit stage")
    outcome = f()
    if options.check:
        check(signed(artifact) == outcome, "Audit drift")
    else:
        save(artifact, outcome)
    print("verified", options.mode, sha_path(artifact))
