"""Read-only reconstruction of optimizer exposures from the signed Train partition."""
from __future__ import annotations

import argparse
import math
from collections import Counter

from psxv2.artifacts import canonical, model_root, sha, sha_path, verify
from psxv2.backbone import tokenizer
from psxv2.ledger import jsonlines
from psxv2.windows import Encoder

from .base import OUT, check, config, get_rows, modules, save, signed
from .sampling import batch_order, pool, records, select_views
from .train import FIT, LOCK, TRACE, census, check_fit, checkpoint, digest_lines, lr_at

OUTPUT = OUT / "optimizer_verified.json"


def check_trace(file, receipt):
    check(sha_path(file) == receipt["sha256"], "Changed optimizer trace")
    total = 0
    for row in jsonlines(file):
        total += 1
        yield row
    check(total == receipt["count"], "Trace length")


def check_exposure(rows, allowed):
    cells, seen, selected = Counter(), set(), [Counter(), Counter()]
    for i, item in enumerate(rows):
        key = item["row"]
        expected = ("D1", "D0", "I1", "I0")[i % 4]
        actual = ("I" if item["indirect"] else "D") + str(item["label"])
        check(item["fold"] == "train" and key in allowed and item["indirect"] == (item["group"] != "D")
              and allowed[key] == (item["root"], item["group"], item["label"])
              and actual == expected and item["slot"] == i % 32 and 0 < item["tokens"] <= 256,
              "Unapproved optimizer row or route")
        check(item["repeat"] in ("base", "balance", "hard")
              and item["replay"] == (item["repeat"] != "base")
              and (item["repeat"] != "hard" or item["label"] == 0),
              "Invalid hard-negative replay")
        selected[int(item["indirect"])][item["repeat"]] += 1
        cells[actual] += 1
        seen.add(key)
    return {"unique_ids": len(seen), "slots": dict(cells), "direct": dict(selected[0]),
            "indirect": dict(selected[1]), "rows": sum(cells.values())}, seen


def check_steps(lines, epoch, cfg):
    rows = list(lines)
    steps = cfg["updates_per_epoch"]
    check(len(rows) == steps, "Short epoch")
    loss, norm = [], []
    for i, row in enumerate(rows, (epoch-1)*steps+1):
        check(row["step"] == i and row["lr"] == lr_at(i, cfg).hex(), "Optimizer schedule")
        loss.append(float.fromhex(row["loss"]))
        norm.append(float.fromhex(row["norm"]))
    check(all(math.isfinite(v) and v >= 0 for v in loss + norm), "Optimizer divergence")
    return {"loss": math.fsum(loss)/steps, "peak_norm_before_clip": max(norm),
            "norm_above_clip": sum(v > cfg["clip"] for v in norm), "steps": steps}


def hard_trace(lines, views):
    membership = {v.key: v.cell for v in views if v.ex.y == 0}
    values, positive = {}, Counter()
    for item in lines:
        k = item["train_view"]
        v = float.fromhex(item["margin"])
        check(k in membership and k not in values and item["fold"] == "train" and math.isfinite(v),
              "Unauthorized mining margin")
        values[k] = v
        positive[membership[k]] += int(v > 0)
    check(set(values) == set(membership), "Incomplete negative scoring")
    return values, {"negative_views": dict(Counter(membership.values())),
                    "positive_margin": dict(positive)}


def reconstruct():
    fit, lock = check_fit(), signed(LOCK)
    again = signed(OUT / "training_repeat.json")
    check(again["prior"] == sha_path(FIT) and again["all_epochs_and_traces_identical"]
          and all(fit[k] == again[k] for k in ("weights", "logs", "lock", "selected_epoch", "finished"))
          and fit["skipped"] == again["skipped"] == 0, "Unstable training")
    cfg = config()["fit"]
    data = get_rows("gradient")
    allowed = {r["id"]: (r["root"], r["g"], r["y"]) for r in data}
    check(len(allowed) == len(data), "Duplicate train ID")
    enc = Encoder(tokenizer(model_root("modern")))
    prepared = pool(data, enc)
    check(prepared[2] == lock["census"], "Changed supervision")
    epochs, seen = [], set()
    for i in range(1, cfg["epochs"]+1):
        verify(checkpoint(i), fit["weights"][str(i)])
        views = select_views(prepared, i, cfg)
        margins, summary = {}, {}
        if i > 1:
            name = f"hardness{i}.jsonl"
            margins, summary = hard_trace(check_trace(TRACE / name, fit["logs"][name]), views)
        ordered = batch_order(views, i, cfg, margins)
        trace = f"exposures{i}.jsonl"
        check(digest_lines(records(ordered, i, cfg)) == fit["logs"][trace], "Order changed")
        if i == 1:
            check(fit["logs"][trace] == lock["first_order"], "Pre-step trace drift")
        stats, keys = check_exposure(check_trace(TRACE / trace, fit["logs"][trace]), allowed)
        seen.update(keys)
        steps = f"steps{i}.jsonl"
        measured = check_steps(check_trace(TRACE / steps, fit["logs"][steps]), i, cfg)
        for old in (fit["epochs"][i-1], again["epochs"][i-1]):
            check(all(old[k] == v for k, v in census(ordered).items()) and old["loss"] == measured["loss"]
                  and old["updates"] == measured["steps"] and old["examples"] == stats["rows"],
                  "Census mismatch")
        epochs.append({"epoch": i, "mining": summary, **stats, **measured})
    total = sum(e["rows"] for e in epochs)
    check(total == lock["sequence_budget"] and all(len(set(e["slots"].values())) == 1 for e in epochs),
          "Unbalanced exposure sequence")
    return {"fit": sha_path(FIT), "repeat": sha_path(OUT / "training_repeat.json"),
            "code": modules("reconstruct"), "epochs": epochs, "rows": total,
            "from_train_only": True, "distinct_rows": len(seen),
            "distinct_roots": len({allowed[k][0] for k in seen}), "train_manifest": config()["manifests"]["train"],
            "order_and_all_weights_exact": True, "exposure_membership": sha(canonical(sorted(seen))),
            "release": False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    compare = cli.parse_args().check
    report = reconstruct()
    if compare:
        check(report == signed(OUTPUT), "Reconstructed optimizer changed")
    else:
        save(OUTPUT, report)
    print("optimizer verified", report["rows"], report["distinct_rows"], report["distinct_roots"],
          sha_path(OUTPUT))
