"""Deterministic per-view train exposures with complete-support supervision."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from .artifacts import canonical, sha
from .windows import Plan


@dataclass(frozen=True, slots=True)
class Example:
    row: str
    root: str
    group: str
    y: int
    family: str
    cuts: tuple[int, ...]
    intervals: tuple
    ids: tuple[int, ...]
    indirect: bool
    replay: bool = False

    def record(self):
        return {"row": self.row, "root": self.root, "group": self.group, "label": self.y,
                "family": self.family, "cuts": self.cuts, "intervals": self.intervals,
                "input_ids_sha256": sha(canonical(self.ids)), "tokens": len(self.ids),
                "indirect": self.indirect, "replay": self.replay}


def make_example(row, doc, encoder, epoch):
    if row["fold"] != "train" or epoch not in (1, 2):
        raise PermissionError("Optimizer is restricted to train")
    if row["g"] != doc.group or sha(row["text"]) != doc.digest:
        raise ValueError("View does not reproduce manifest")
    if row["y"] and not row.get("span"):
        raise ValueError("Full support is mandatory")
    if row["g"] == "R":
        plans = [Plan(doc, encoder, ()), Plan(doc, encoder)]
        if epoch == 2:
            plans.reverse()
    else:
        plans = [Plan(doc, encoder)]
    for plan in plans:
        if plan.cuts:
            # Matched intact and joint representations. Partial positives
            # never inherit the whole-root label, including on fallback.
            windows = plan.joint
        else:
            windows = plan.local
        eligible = [w for w in windows if w.witness(doc.text, row.get("span")) == row["y"]]
        if not eligible:
            continue
        index = (int(row["id"][:8], 16) + epoch - 1) % len(eligible)
        w = eligible[index]
        return Example(row["id"], row["root"], row["g"], row["y"], w.family,
                       plan.cuts, w.intervals, plan.ids(w), plan.indirect)
    return None


def prepare(rows, cache, encoder):
    if any(r["fold"] != "train" for r in rows):
        raise PermissionError("Wrong split")
    originals = {r["id"]: r for r in rows if not r.get("augmented")}
    variants = {}
    for row in rows:
        if not row.get("augmented"):
            continue
        matches = set(row["parents"]) & originals.keys()
        if len(matches) != 1:
            raise ValueError("Lost training augmentation parent")
        parent = matches.pop()
        if (row["root"] != originals[parent]["root"] or row["y"] != originals[parent]["y"]
                or row["g"] != originals[parent]["g"] or parent in variants):
            raise ValueError("Ambiguous training variant")
        variants[parent] = row
    schedule = {1: [], 2: []}
    skipped, counts = [], Counter()
    for key, original in originals.items():
        first = cache.load(original)
        for epoch in (1, 2):
            row = variants.get(key, original) if epoch == 2 else original
            doc = cache.load(row) if row is not original else first
            case = make_example(row, doc, encoder, epoch)
            if case is None and row is not original:
                case = make_example(original, first, encoder, epoch)
            if case is None:
                skipped.append({"id": row["id"], "epoch": epoch, "reason": "no_complete_window"})
                continue
            schedule[epoch].append(case)
            counts[f"{epoch}_{case.group}_{case.y}_{case.family}"] += 1
    return schedule, skipped, dict(counts)


def order(examples, seed, epoch, replay=(), batch=32):
    """One per canonical training view, then additional train-only replays."""
    by_id = {e.row: e for e in examples}
    if len(by_id) != len(examples) or len(set(replay)) != len(replay):
        raise ValueError("Duplicate train or hard-negative ID")
    if any(key not in by_id or by_id[key].y for key in replay) or (epoch == 1 and replay):
        raise PermissionError("Unauthorized optimizer exposure")
    combined = list(examples) + [replace(by_id[key], replay=True) for key in replay]
    combined.sort(key=lambda x: sha(f"{seed}|{epoch}|{int(x.replay)}|{x.row}"))
    size = len(combined) // batch * batch
    if not size:
        raise ValueError("No complete optimizer batch")
    return combined[:size], [{"id": case.row, "epoch": epoch, "replay": case.replay,
                              "reason": "tail_without_full_batch"} for case in combined[size:]]


def exposures(examples, epoch, first, batch=32):
    for j, e in enumerate(examples):
        yield {**e.record(), "epoch": epoch, "step": first + j // batch,
               "slot": j % batch, "fold": "train"}
