"""Measure actual validation scoring on deterministic cohorts before calibration."""
from __future__ import annotations

import argparse
import time
from collections import Counter
from contextlib import ExitStack

import numpy as np

from .artifacts import REPORTS, canonical, sha, write
from .inference import configure, engine_for
from .ledger import load_fold
from .observations import block_scores, case_id
from .predict import policy
from .protocol import GROUPS, sign_local
from .render_cache import Parsed
from .training import require_allocation


def draw(available, g, n=256):
    # One distinct root per stratum, include the longest recorded object.
    group = [r for r in available if r["g"] == g and r["role"] != "replacement_control"]
    longest = min(group, key=lambda r: (-len(r["text"].encode()), r["id"]))
    result = {longest["root"]: longest}
    for row in sorted(group, key=lambda r: sha("17|profile|" + r["id"])):
        result.setdefault(row["root"], row)
        if len(result) == n:
            break
    return list(result.values())


def bench(alias, frozen):
    configure()
    require_allocation()
    if (REPORTS / "selection.json").exists():
        raise PermissionError("Development profiling is complete")
    path = REPORTS / "runs" / alias / ("profile_reference.json" if frozen else "profile_routed.json")
    available = [*load_fold("val_fit", purpose="stack"), *load_fold("val_select", purpose="validation")]
    engine = engine_for(alias, frozen=frozen)
    profiles = {}
    with ExitStack() as context:
        caches = {k: context.enter_context(Parsed(k)) for k in ("val_fit", "val_select")}
        for group in GROUPS:
            rows = draw(available, group)
            if not rows:
                raise RuntimeError("No development inputs for profile")
            initial = engine.batches.stats()
            counters, bins = Counter(), Counter()
            parser_times, load_times = [], []
            start = time.perf_counter()
            lineage = []
            for i in range(0, len(rows), 32):
                block = []
                for row in rows[i:i + 32]:
                    mode = "packet" if group == "R" else "original"
                    meta = case_id(row, mode)
                    cache = caches[row["fold"]]
                    t0 = time.perf_counter()
                    try:
                        doc, err = cache.load(row), None
                        counters["aligned_atoms"] += sum(a.reversible for a in doc.atoms)
                        counters["atoms"] += len(doc.atoms)
                    except ValueError as e:
                        doc, err = None, type(e).__name__
                    elapsed = time.perf_counter() - t0
                    load_times.append(elapsed)
                    parser_times.append(cache.index[row["id"]]["seconds"] if group in ("P", "H")
                                        else elapsed)
                    bins[row["fold"]] += 1
                    lineage.append(row["id"])
                    block.append((row, meta, doc, err))
                for record in block_scores(block, engine):
                    counters["layout_scores"] += len(record["views"])
                    counters["failed"] += int(bool(record["failure"]))
                    for v in record["views"]:
                        counters.update(v.get("counts", {}))
                        counters["tokens"] += v.get("tokens", 0)
            end = time.perf_counter()
            final = engine.batches.stats()
            elapsed = end - start
            total = elapsed + (sum(parser_times) - sum(load_times) if group in ("P", "H") else 0.)
            profiles[group] = {"n": len(rows), "input_sha256": sha(canonical(lineage)),
                               "max_bytes": max(len(r["text"].encode()) for r in rows),
                               "folds": dict(bins), "counts": dict(counters), "seconds": elapsed,
                               "uncached": final["uncached"] - initial["uncached"],
                               "requested": final["requests"] - initial["requests"],
                               "inference_s": final["inference_seconds"] - initial["inference_seconds"],
                               "parse_s": sum(parser_times), "parse_p95_s": float(np.quantile(parser_times, .95)),
                               "cache_read_s": sum(load_times),
                               "forecast_12000_seconds_plus_25pct": 1.25 * total * 12000 / len(rows)}
            print("profile", group, len(rows), dict(counters), round(elapsed, 2), flush=True)
    record = {"alias": alias, "frozen_reference": frozen, "policy": policy(alias),
              "profiles": profiles, "engine": engine.batches.stats(),
              "scope": "dev scoring and parsing only, without any generation, tools or edits",
              "forecast_seconds": sum(v["forecast_12000_seconds_plus_25pct"] for v in profiles.values()),
              "release": False}
    print(write(path, sign_local(record)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("alias", choices=("modern", "base", "small", "distil"))
    cli.add_argument("--frozen", action="store_true")
    opts = cli.parse_args()
    bench(opts.alias, opts.frozen)
