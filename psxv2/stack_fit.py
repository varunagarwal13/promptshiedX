"""Supervise the candidate stack once, only on the mining fold."""
from __future__ import annotations

import argparse
import time
from collections import Counter

from .artifacts import LOCAL, REPORTS, canonical, sha, sha_path, write
from .inference import configure, engine_for
from .ledger import code_identity, commitments, load_fold, write_lines
from .observations import records
from .protocol import sign_local
from .render_cache import Parsed
from .stack import Witness, fit_stack
from .training import control_run, require_allocation


def run(alias):
    configure()
    require_allocation()
    control_run(alias)
    start = time.perf_counter()
    target = REPORTS / "runs" / alias
    if (target / "stack.json").exists():
        raise PermissionError("Stack is already fitted")
    engine = engine_for(alias, unstacked=True)
    rows = load_fold("val_fit", purpose="stack")
    allowed = {row["root"] for row in rows}
    supervised, assignments, census = [], [], Counter()
    with Parsed("val_fit") as cache:
        for batch in records(cache, rows):
            if any(err for _, _, _, err in batch):
                raise RuntimeError("Cannot silently omit a failed fitting view")
            results = engine.views([d for _, _, d, _ in batch])
            for (row, meta, doc, _), (scan,) in zip(batch, results, strict=True):
                for o in scan.opportunities:
                    y = o.window.witness(doc.text, row.get("span"))
                    label = str(y) if y is not None else "partial_masked"
                    census[f"{row['g']}_{o.window.family}_{label}"] += 1
                    assignments.append({"row": row["id"], "root": row["root"], "fold": "val_fit",
                                        "case": meta["case"], "g": row["g"], "label": y,
                                        "family": o.window.family, "intervals": o.window.intervals,
                                        "signal_sha256": sha(canonical(
                                            [o.signal.base, o.signal.structural]))})
                    if y is not None:
                        supervised.append(Witness(row["root"], row["fold"], y, o.signal))
    out = LOCAL / "runs" / alias / "witnesses.jsonl"
    binding = write_lines(out, assignments)
    stack = fit_stack(supervised, allowed)
    info = {"alias": alias, "training_sha256": sha_path(target / "training.json"),
            "manifests": commitments(), "stack": stack.record(), "witness_log": binding,
            "census": dict(census), "inference": engine.batches.stats(),
            "fit_role": "val_fit", "seconds": time.perf_counter()-start,
            "code": code_identity(("stack", "scoring", "observations", "stack_fit", "inference"))}
    print("stack", stack.diagnostic, dict(census), write(target / "stack.json", sign_local(info)),
          flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("alias")
    run(parser.parse_args().alias)
