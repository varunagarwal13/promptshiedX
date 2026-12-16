"""Immutable, role-checked full-panel predictions, without seeing protected inputs."""
from __future__ import annotations

import argparse
import hashlib
import time
from collections import Counter

import torch

from .artifacts import LOCAL, REPORTS, canonical, read, sha_path, write
from .inference import configure, engine_for
from .ledger import code_identity, commitments, jsonlines, load_fold, write_lines
from .observations import MODES, REFERENCE, case_id, cases, combine, key, score_list
from .protocol import Fold, sign_local, verify_local
from .render_cache import Parsed, paths
from .training import control_run, require_allocation

POLICY_CODE = ("artifacts", "backbone", "inference", "ir", "native", "observations", "pdf",
               "predict", "protocol", "render_cache", "risk", "scoring", "stack",
               "static_html", "windows", "gateway")


def policy(alias):
    target = REPORTS / "runs" / alias
    record = verify_local(read(target / "training.json"))
    stack = verify_local(read(target / "stack.json"))
    if (stack["training_sha256"] != sha_path(target / "training.json")
            or stack["manifests"] != commitments() or not record["finished"]):
        raise RuntimeError("Model and stack do not share one training receipt")
    return {"alias": alias, "training": sha_path(target / "training.json"),
            "stack": sha_path(target / "stack.json"), "commitments": commitments(),
            "environment": sha_path(REPORTS / "environment.json"),
            "reference_model": sha_path(REPORTS / "models" / "protectai.json"),
            "source_model": sha_path(REPORTS / "models" / (alias + ".json")),
            "code": code_identity(POLICY_CODE), "release": False}


def locations(alias, fold, frozen):
    if alias not in ("modern", "base", "small", "distil"):
        raise ValueError("Unregistered model")
    name = {"val_select": "validation", "calib": "calibration"}[Fold(fold).value]
    stem = name + ("_reference" if frozen else "_routed")
    return (LOCAL / "runs" / alias / (stem + ".jsonl"),
            REPORTS / "runs" / alias / (stem + ".json"))


def gate(alias, fold, *, repeat=False):
    require_allocation()
    if fold == "val_select":
        if not repeat:
            control_run(alias)
    elif fold == "calib":
        lock = verify_local(read(REPORTS / "selection.json"))
        if not lock["frozen"] or lock["alias"] != alias or lock["policy"] != policy(alias):
            raise PermissionError("No matching lock")
        if repeat:
            raise PermissionError("No calibration reruns")
    else:
        raise PermissionError("Unknown scoring role")


def predict(alias, fold, frozen, repeat=False):
    gate(alias, fold, repeat=repeat)
    configure()
    dest, receipt = locations(alias, fold, frozen)
    if receipt.exists() and not repeat:
        raise PermissionError("Result exists")
    before = time.perf_counter()
    lock = policy(alias)
    rows = load_fold(fold, purpose="validation" if fold == "val_select" else "calibrate")
    engine = engine_for(alias, frozen=frozen)
    sampling = time.perf_counter()
    expected = [case_id(r, mode) for r, mode in cases(rows)]
    counts, views, failed, totals = Counter(), Counter(), Counter(), Counter()

    def collect(cache):
        for n, (data, meta) in enumerate(zip(score_list(rows, cache, engine), expected, strict=True), 1):
            if any(data[k] != v for k, v in meta.items()):
                raise ValueError("Misattributed score")
            g = meta["g"]
            counts[g] += 1
            views[g] += len(data["views"])
            if data["failure"]:
                failed[g] += 1
            for v in data["views"]:
                if frozen:
                    totals["split_excess"] += v.get("extra_native_slices", 0)
                    totals["views_with_truncated_suffix"] += int(v.get("unseen_suffix_tokens", 0) > 0)
                else:
                    totals.update(v.get("counts", {}))
            if n % 1000 == 0:
                print(fold, "frozen" if frozen else "routed", n, "/", len(expected),
                      "uncached", engine.batches.unique, "seconds",
                      round(time.perf_counter() - sampling, 2), "failures", dict(failed), flush=True)
            yield data

    with Parsed(fold) as cache:
        if repeat:
            previous = verify_local(read(receipt))
            if previous["policy"] != lock or sha_path(dest) != previous["ledger"]["sha256"]:
                raise ValueError("Existing prediction lock is invalid")
            h = hashlib.sha256()
            for item in collect(cache):
                h.update(canonical(item) + b"\n")
            if h.hexdigest() != previous["ledger"]["sha256"]:
                raise ValueError("Repeated validation logits differ")
            verified = {"scope": "recomputed_validation_only", "sha256": h.hexdigest(),
                        "prior": sha_path(receipt), "identical": True, "observations": len(expected)}
            print("repeat", write(receipt.with_suffix(".repeat.json"), sign_local(verified)))
            return
        logged = write_lines(dest, collect(cache))
    if lock != policy(alias):
        raise RuntimeError("Policy changed during scoring")
    result = {"fold": fold, "alias": alias, "frozen": frozen, "policy": lock,
              "parser": sha_path(paths(fold)[2]), "ledger": logged, "cases": dict(counts),
              "views": dict(views), "failed": dict(failed), "opportunities": dict(totals),
              "inference": engine.batches.stats(), "load_seconds": sampling-before,
              "scoring_seconds": time.perf_counter()-sampling,
              "reserved_MiB": torch.cuda.max_memory_reserved()/2**20,
              "scores": list(REFERENCE if frozen else MODES)}
    print("locked predictions", write(receipt, sign_local(result)), dict(counts), dict(failed),
          result["inference"], flush=True)


def paired(alias, fold, rows):
    logs = []
    digest = policy(alias)
    for frozen in (False, True):
        dest, receipt = locations(alias, fold, frozen)
        record = verify_local(read(receipt))
        if (record["policy"] != digest or record["fold"] != fold or record["frozen"] != frozen
                or record["ledger"]["sha256"] != sha_path(dest)
                or record["parser"] != sha_path(paths(fold)[2])):
            raise ValueError("Prediction receipt differs from inputs")
        logs.append(jsonlines(dest))
    seen = set()
    for a, b, (row, mode) in zip(*logs, cases(rows), strict=True):
        sample = combine(a, b)
        if (key(sample) in seen or any(sample[k] != v for k, v in case_id(row, mode).items())
                or row["fold"] != fold):
            raise RuntimeError("Repeated, unpaired or misaligned observation")
        seen.add(key(sample))
        yield row, sample


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("alias", choices=("modern", "base", "small", "distil"))
    cli.add_argument("fold", choices=("val_select", "calib"))
    cli.add_argument("--frozen", action="store_true")
    cli.add_argument("--repeat", action="store_true")
    opts = cli.parse_args()
    predict(opts.alias, opts.fold, opts.frozen, opts.repeat)
