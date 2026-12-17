"""Shape-stable offline passes on signed development data. No configurable paths."""
from __future__ import annotations

import argparse
import time
from collections import Counter

import torch

from psxv2.artifacts import REPORTS, model_root, sha_path
from psxv2.backbone import load_model, tokenizer
from psxv2.inference import Predict, configure, engine_for
from psxv2.ledger import jsonlines, write_lines
from psxv2.observations import REFERENCE, case_id, cases, combine, key, score_list
from psxv2.predict import locations, policy
from psxv2.render_cache import Parsed, paths
from psxv2.scoring import Engine
from psxv2.windows import Encoder

from .base import OUT, ROLES, STORE, check, config, get_rows, modules, save, signed
from .features import observed
from .train import FIT, check_fit, checkpoint, digest_lines

INPUTS = ("modern", "specialist", "reference")
READS = ("fusion", "threshold", "report")
PREDICTION_CODE = ("base", "train", "sampling", "generate", "features", "surfaces")


def targets(role, part):
    if role not in READS or part not in INPUTS:
        raise PermissionError("Outside feature extraction contract")
    stem = f"{role}_{part}"
    if part == "reference" and role != "fusion":
        return locations("modern", ROLES[role], True)
    return STORE / "features" / (stem + ".jsonl"), OUT / "features" / (stem + ".json")


def repeat_path(role, part):
    targets(role, part)
    return OUT / "features" / f"{role}_{part}.repeat.json"


def identity(role):
    if role not in READS:
        raise PermissionError("Unknown role")
    result = {"code": modules(*PREDICTION_CODE), "training": sha_path(FIT),
              "training_repeat": sha_path(OUT / "training_repeat.json"),
              "models": {a: sha_path(REPORTS / "models" / (a + ".json"))
                         for a in ("modern", "protectai")},
              "study": config()["manifests"], "parser": sha_path(paths(ROLES[role])[2])}
    if role != "fusion":
        result["freeze"] = sha_path(OUT / "freeze.json")
    if role == "report":
        result["thresholds"] = sha_path(OUT / "thresholds.json")
    return result


def admission(role, repeat):
    if role not in READS:
        raise PermissionError("Unregistered role")
    check_fit()
    again = signed(OUT / "training_repeat.json")
    check(again["prior"] == sha_path(FIT) and again["all_epochs_and_traces_identical"],
          "Training replay required")
    if role == "fusion" and not repeat:
        check(not (OUT / "freeze.json").exists(), "Fusion already frozen")
    if role != "fusion":
        from .freeze import verify_frozen
        verify_frozen()
    if role == "threshold" and not repeat:
        check(not (OUT / "thresholds.json").exists(), "No threshold refit")
    if role == "report":
        from .calibrate import verify_thresholds
        verify_thresholds()


def checked(role, part):
    location, receipt = targets(role, part)
    if role != "fusion":
        lock = signed(OUT / "freeze.json")
        check(lock["frozen"] and lock["manifests"] == config()["manifests"], "Premature join")
    if role == "report":
        check(signed(OUT / "thresholds.json")["freeze"] == sha_path(OUT / "freeze.json"),
              "Premature assessment")
    evidence = signed(receipt)
    check(evidence["fold"] == ROLES[role] and sha_path(location) == evidence["ledger"]["sha256"],
          "Changed input ledger")
    if part == "reference" and role != "fusion":
        check(evidence["policy"] == policy("modern") and evidence["alias"] == "modern"
              and evidence["frozen"] and evidence["scores"] == list(REFERENCE)
              and evidence["parser"] == sha_path(paths(ROLES[role])[2]), "Comparator changed")
    else:
        check(evidence["part"] == part and evidence["context"] == identity(role), "Policy drift")
    return evidence


def proof(role, part):
    data = checked(role, part)
    location = repeat_path(role, part)
    replay = signed(location)
    check(replay["ledger"] == data["ledger"] and replay["identical"]
          and replay["context"] == identity(role) and replay["part"] == part
          and replay["prior"] == sha_path(targets(role, part)[1]), "Inconsistent repeat")
    return {"receipt": replay["prior"], "replay": sha_path(location), "ledger": data["ledger"]}


def aligned(rows, role):
    """A strict join on every case, root, input manifest, cut, layout and semantic span."""
    if role not in READS:
        raise PermissionError("Unknown role")
    logs, counts = [], []
    for part in INPUTS:
        rec = checked(role, part)
        counts.append(rec["ledger"]["count"])
        logs.append(jsonlines(targets(role, part)[0]))
    seen = set()
    for a, b, c, (row, mode) in zip(*logs, cases(rows), strict=True):
        result = combine(combine(a, b), c)
        check(key(result) not in seen and row["fold"] == ROLES[role]
              and all(result[k] == v for k, v in case_id(row, mode).items()),
              "Repeated, missing or misbound evidence")
        seen.add(key(result))
        if not result["failure"]:
            for v in result["views"]:
                check(set(v["scores"]) == set(REFERENCE), "Invalid controls")
                for choice in ("full", "within"):
                    left, right = v["modern"][choice], v["specialist"][choice]
                    check(all(left[k] == right[k] for k in ("signature", "flags", "spans", "offered")),
                          "Nonidentical semantic views")
        yield row, result
    check(len(seen) and set(counts) == {len(seen)}, "Unpaired denominator")


def run(role, part, repeat):
    path, receipt = targets(role, part)
    prior_ref = part == "reference" and role != "fusion"
    if prior_ref and not repeat:
        raise PermissionError("Only a byte replay can access the archived control here")
    destination = repeat_path(role, part) if repeat else receipt
    check(not destination.exists() and (repeat or not path.exists()), "Evidence already exists")
    begin = time.perf_counter()
    admission(role, repeat)
    source = identity(role)
    if repeat:
        previous = checked(role, part)
    configure(config()["fit"]["seed"])
    rows = get_rows(role)
    expected = [case_id(r, mode) for r, mode in cases(rows)]
    if part == "modern":
        enc = Encoder(tokenizer(model_root("modern")))
        engine = Engine(enc, Predict(load_model(checkpoint(3), trainable=False).to("cuda"), enc.pad))
    else:
        engine = engine_for("modern", frozen=True)
    collect = score_list if part == "reference" else observed
    counts, views, errors, units, capped = (Counter() for _ in range(5))
    t0 = time.perf_counter()

    def emit(cache):
        for i, (r, meta) in enumerate(zip(collect(rows, cache, engine), expected, strict=True), 1):
            check(all(r[k] == v for k, v in meta.items()), "Wrong case")
            g = r["g"]
            counts[g] += 1
            views[g] += len(r["views"])
            if r["failure"]:
                errors[g] += 1
            elif part != "reference":
                for v in r["views"]:
                    for choice in ("full", "within"):
                        entry = v[part][choice]
                        units[choice] += entry["windows"]
                        capped[choice] += int(entry["spans"] < entry["offered"])
            if i % 1000 == 0:
                print(role, part, "replay" if repeat else "write", i, "/", len(expected),
                      engine.batches.unique, "uncached", round(time.perf_counter()-t0, 1),
                      "s", dict(errors), flush=True)
            yield r

    with Parsed(ROLES[role]) as cache:
        ledger = digest_lines(emit(cache)) if repeat else write_lines(path, emit(cache))
    check(ledger["count"] == len(expected) and source == identity(role), "Run identity changed")
    info = {"part": part, "fold": ROLES[role], "ledger": ledger, "context": source,
            "cases": dict(counts), "layouts": dict(views), "forced": dict(errors),
            "layout_auxiliary_windows": dict(units), "layouts_with_scope_limit": dict(capped),
            "inference": engine.batches.stats(), "load_s": t0-begin,
            "seconds": time.perf_counter()-t0, "reserved_MiB": torch.cuda.max_memory_reserved()/2**20,
            "release": False}
    if repeat:
        check(ledger == previous["ledger"], "Recomputed logits or order differ")
        info.update({"identical": True, "prior": sha_path(receipt)})
    print("finished", role, part, repeat, save(destination, info), dict(counts),
          "failures", dict(errors), "seconds", round(info["seconds"], 2), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("role", choices=READS)
    cli.add_argument("part", choices=INPUTS)
    cli.add_argument("--repeat", action="store_true")
    a = cli.parse_args()
    run(a.role, a.part, a.repeat)
