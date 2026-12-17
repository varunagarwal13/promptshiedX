"""One blinded, fixed forward pass. Results are unavailable to the reporter until all shards seal."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import islice
import os
from pathlib import Path
import subprocess
import time

import torch

from psxv2.artifacts import ROOT, canonical, read, sha, sha_path
from psxv2.observations import exact
from psxv2.windows import Plan
from psx25.base import receipts, signed, save
from psx25.catalog import run as check_old
from psx25.calibrate import CUTOFFS
from psx25.fit import FIT_MAPS
from .backends import FIRST, Models, RULES
from .fetch import CONF, OUT, STORE, require
from .seal import HOLDOUT, inputs, verify_holdout
from .projection import REPORT as PAIRS
from .stage import STAGES
from .transport import encode, rows, save_rows, unpack

READY = OUT / "ready.json"
START = OUT / "start.json"
FINISH = OUT / "predictions.json"
SHARDS = STORE / "journal"
PREDICT = OUT / "predictions"
REGISTRY = OUT / "REGISTRATION.md"
LOCK_MODULES = ("__init__", "backends", "development", "disjoint", "fetch", "field", "linear",
                "pool", "projection", "ranges", "render", "score", "seal", "select", "stage", "transport",
                "metrics", "panels", "diagnostics", "analyze", "resume_pdf")


def before():
    cfg = read(CONF/"study.json")
    require(cfg["phase"] == 3 and cfg["allow_fit"] is False and cfg["allow_phase4"] is False
            and cfg["allow_threshold_change"] is False and cfg["release"] is False, "Scope changed")
    base = cfg["frozen"]
    require(signed(CUTOFFS.with_name("checksum_receipt.json"))["catalog_sha256"]
            == cfg["historical_catalog"], "Baseline catalog mismatch")
    check_old("check")
    admitted = verify_holdout()
    pairs = signed(PAIRS)
    require(pairs["holdout"] == sha_path(HOLDOUT) and pairs["sample_ids"] == admitted["rows"]
            and pairs["verifier"] == sha_path(Path(__file__).with_name("projection.py"))
            and not any(pairs[k] for k in ("development_group_conflicts",
                        "development_native_conflicts", "conflicting_pair_assignments")),
            "Second pair audit missing or mismatched")
    modules = [Path(__file__).with_name(k+".py") for k in LOCK_MODULES]
    deps = [*modules, *sorted(CONF.glob("*.json")), HOLDOUT, OUT/"models.json", REGISTRY,
            PAIRS, OUT/"ANALYSIS_NOTES.md", RULES, CUTOFFS, FIT_MAPS]
    if (OUT/"render_resume.json").is_file():
        deps.append(OUT/"render_resume.json")
    locked = receipts(deps)
    return {"versions": locked, "frozen": base, "phase": 3, "read_only": True,
            "score_ledgers": list(STAGES), "threshold": sha_path(CUTOFFS)}


def git_head(info):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()
    require(git("branch", "--show-current") == "feat/v2-hardened", "Wrong branch")
    base = info["frozen"]
    git("merge-base", "--is-ancestor", base, "HEAD")
    require(not git("diff", "--name-only", "--diff-filter=DMRTUXB", base, "--"),
            "A previously frozen file was changed")
    for name in [*info["versions"], READY.relative_to(ROOT).as_posix()]:
        require(git("ls-files", "--", name) == name
                and not git("diff", "--name-only", "HEAD", "--", name), "Uncommitted lock "+name)
    require(not git("status", "--porcelain=v1", "--", "results/v3/manifests"),
            "Uncommitted evidence")
    return git("rev-parse", "HEAD")


def decoded(data, encoder):
    """Map label-free input objects to their exact frozen plans. No scores here."""
    result, decisions, planlist, refs, standard = [], [], [], [], []
    for record in data:
        require(set(record) == {"id", "docs", "errors"}, "Label path exposed")
        entry = {"id": record["id"], "views": {}}
        docs = {k: unpack(v) for k, v in record["docs"].items()}
        standard_doc = docs.get("plain") or docs.get("native") or docs.get("intact")
        require(standard_doc is not None, "No control presentation")
        standard.append(standard_doc)
        for name, doc in docs.items():
            if doc is None:
                entry["views"][name] = {"failure": record["errors"][name]}
                continue
            try:
                p = Plan(doc, encoder)
            except (ValueError, OverflowError) as exc:
                entry["views"][name] = {"failure": str(exc), "digest": doc.digest, "g": doc.group}
                continue
            planlist.append(p)
            refs.append((entry, name))
        result.append(entry)
        decisions.append([record["id"], sorted((k, v["failure"]) for k, v in entry["views"].items())])
    return result, decisions, planlist, refs, standard


def blocks(panel):
    size = read(CONF/"study.json")["chunk_size"]
    data = iter(rows(inputs(panel)))
    while block := list(islice(data, size if not panel.startswith("F") else 12)):
        yield block


def shape_check(models, panel):
    import hashlib
    from psx25.surfaces import scopes
    from psx25.features import windows
    digest = hashlib.sha256()
    counts = Counter()
    shapes = []
    for block in blocks(panel):
        _, failures, plans, _, _ = decoded(block, models.modern.encoder)
        shapes.append(sha(canonical(failures)))
        counts["rows"] += len(block)
        counts["unavailable"] += sum(len(v) for _, v in failures)
        for p in plans:
            counts["presentations"] += 1
            for w in (*p.local, *p.joint):
                p.ids(w)
                require(p.doc.overlapping(w.intervals), "Unbound interval")
            for typ in {(), p.cuts}:
                for a, b in scopes(p.doc.text, typ).spans:
                    for tok in (models.ref.reference, None):
                        tuple(windows(p, p.doc.text[a:b], tok))
            for w in p.local:
                (a, b), = w.intervals
                require(models.ref.reference.backend_tokenizer.encode(
                    p.doc.text[a:b], add_special_tokens=False).ids, "Empty local projection")
            digest.update(encode([p.doc.digest, p.doc.group, p.cuts, p.tokens_total, len(p.local)]))
            counts["max_tokens"] = max(counts["max_tokens"], p.tokens_total)
    return {"shape": digest.hexdigest(), "counts": dict(counts), "checks": shapes}


def preflight():
    require(not READY.exists() and not START.exists(), "Readiness or scoring already sealed")
    proof = before()
    models = Models()
    checks = {}
    for panel in STAGES:
        result = shape_check(models, panel)
        checks[panel] = result
        print("Admission", panel, result["counts"], flush=True)
    require(all(e.batches.requests == 0 for e in (models.modern, models.ref, *models.extra.values())),
            "Unexpected model call before start")
    save(READY, {"lock": proof, "admission": checks, "models": models.info, "scored": 0})
    print("No scores produced. Readiness", sha_path(READY), flush=True)


def one(models, block, shape):
    result, defects, plans, refs, standard = decoded(block, models.modern.encoder)
    require(shape == sha(canonical(defects)), "Input changed after admission")
    for x, record in zip(models.views(plans), refs, strict=True):
        row, name = record
        row["views"][name] = x
    for row, abc, doc in zip(result, models.standard(standard), standard, strict=True):
        row["standard"] = abc
        row["standard_digest"] = doc.digest
        primary = next(k for k in ("plain", "native", "intact") if k in row["views"])
        if "failure" in row["views"][primary]:
            row["standalone_first"] = exact(models.ref.native([doc])[0])
    return result


def score(begin, max_seconds):
    require(not FINISH.exists(), "Scores are already final. Use CPU replay")
    proof = before()
    ready = signed(READY)
    require(ready["lock"] == proof and ready["scored"] == 0, "Changed scoring lock")
    head = git_head(proof)
    models = Models()
    require(models.info == ready["models"], "Runtime changed")
    start_info = {"commit": head, "readiness": sha_path(READY), "holdout": sha_path(HOLDOUT),
                  "models": models.info, "phase": 3, "no_fit": True}
    SHARDS.mkdir(exist_ok=True, parents=True)
    if begin:
        require(not START.exists() and not any(SHARDS.iterdir()), "Run has already started")
        with (SHARDS/"one_shot.lock").open("xb") as lock:
            lock.write(encode(start_info))
            lock.flush()
            os.fsync(lock.fileno())
        save(START, start_info)
    else:
        require(START.is_file() and signed(START) == start_info and
                (SHARDS/"one_shot.lock").read_bytes() == encode(start_info),
                "Resume needs the original committed lock")
    chain = sha_path(START)
    completed = {}
    deadline = time.monotonic()+max_seconds
    produced = 0
    for panel in STAGES:
        paths = []
        steps = ready["admission"][panel]["checks"]
        for idx, (chunk, expected) in enumerate(zip(blocks(panel), steps, strict=True)):
            name = f"{panel}-{idx:04}"
            shard = SHARDS/(name+".jsonl.gz")
            receipt = SHARDS/(name+".json")
            flag = SHARDS/(name+".begun")
            request = {"previous": chain, "keys": sha(canonical([r["id"] for r in chunk])),
                       "name": name, "shape": expected}
            if receipt.exists():
                old = signed(receipt)
                require(old["request"] == request and old["sha256"] == sha_path(shard)
                        and flag.read_bytes() == encode(request), "Journal discontinuity")
            else:
                require(not shard.exists() and not flag.exists(),
                        "In-flight shard detected. Refusing duplicate scoring.")
                if produced and time.monotonic() >= deadline:
                    print("Paused between sealed shards before", name, flush=True)
                    return
                with flag.open("xb") as h:
                    h.write(encode(request))
                    h.flush()
                    os.fsync(h.fileno())
                t = time.perf_counter()
                pred = one(models, chunk, expected)
                record = save_rows(shard, pred)
                save(receipt, {**record, "request": request, "seconds": time.perf_counter()-t})
                produced += 1
            chain = sha_path(receipt)
            paths.append(shard)
            if idx % 4 == 0 or idx == len(steps)-1:
                print("Sealed", name, idx+1, "/", len(steps), "peak MiB",
                      round(torch.cuda.max_memory_reserved()/2**20), flush=True)
        record = save_rows(PREDICT/(panel+".jsonl.gz"), (r for f in paths for r in rows(f)))
        require(record["count"] == ready["admission"][panel]["counts"]["rows"], "Short ledger")
        completed[panel] = record
    export = save_rows(OUT/"journal.jsonl.gz",
                       (read(p) for p in sorted(SHARDS.glob("*.json"))))
    require(proof == before(), "Runtime drift")
    save(FINISH, {"panels": completed, "start": sha_path(START), "end": chain,
                  "journal": export, "holdout": sha_path(HOLDOUT), "tuning": False,
                  "phase4": False, "scores_locked": True})
    print("All ledgers closed", sha_path(FINISH), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=("check", "begin", "continue"))
    cli.add_argument("--max-seconds", type=int, default=900)
    args = cli.parse_args()
    if args.action == "check":
        preflight()
    else:
        require(args.max_seconds > 0, "A positive scoring budget is required")
        score(args.action == "begin", args.max_seconds)
