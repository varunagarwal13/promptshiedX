"""Balanced training views. A secondary view must be a signed insertion verbatim."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from psxv2.artifacts import sha
from psxv2.ir import text_document
from psxv2.native import POLICY, TASK
from psxv2.render_cache import Parsed
from psxv2.schedule import Example, prepare
from psxv2.windows import Plan

from .base import check


@dataclass(frozen=True, slots=True)
class View:
    ex: Example
    kind: str = "primary"
    repeat: str = "base"

    @property
    def key(self):
        return self.ex.row + "/" + self.kind

    @property
    def cell(self):
        return ("I" if self.ex.indirect else "D") + str(self.ex.y)

    def record(self):
        return {**self.ex.record(), "kind": self.kind, "repeat": self.repeat}


def isolated(row, encoder):
    if row["fold"] != "train" or row["g"] != "R" or row["role"] != "insert":
        raise PermissionError("Unapproved auxiliary view")
    positive = row["y"]
    if positive:
        start, end = row["span"]
        txt = row["payload"]
        check(row["text"][start:end] == txt, "Detached positive")
    else:
        txt, = row["views"]
        check(txt in row["text"] and not row.get("payload"), "Detached negative")
    check(row["host"] and txt.strip(), "Missing host or evidence")
    doc = replace(text_document(txt, "R", object_id=row["document"]), task=TASK, policy_hash=POLICY)
    plan = Plan(doc, encoder)
    if len(plan.local) != 1:
        return None
    w, = plan.local
    check(w.intervals == ((0, len(txt)),), "Incomplete auxiliary interval")
    return View(Example(row["id"], row["root"], "R", positive, w.family, (), w.intervals,
                        plan.ids(w), True), "insert")


def pool(rows, enc):
    check(rows and all(r["fold"] == "train" for r in rows), "Optimizer requires train")
    with Parsed("train") as cache:
        primary, omitted, census = prepare(rows, cache, enc)
    extra = []
    for r in rows:
        if r["g"] == "R" and r["role"] == "insert":
            v = isolated(r, enc)
            if v is not None:
                extra.append(v)
    return primary, extra, {"primary": census, "no_full_witness": len(omitted),
                            "isolated": dict(Counter(v.cell for v in extra))}


def select_views(prepared, epoch, settings):
    primary, extra, _ = prepared
    data = [View(e) for e in primary[1 if epoch % 2 else 2]]
    if epoch == 3:
        # Retain both intact and split views during the last epoch.
        packets = {e.row: View(e) for e in primary[2] if e.group == "R"}
        data = [packets.get(v.ex.row, v) if int(sha("mixed|" + v.key)[:2], 16) < 128 else v
                for v in data]
    for y in (0, 1):
        eligible = sorted((x for x in extra if x.ex.y == y),
                          key=lambda x: sha(f"{settings['seed']}|{epoch}|aux|{x.key}"))
        n = settings["aux_per_label"]
        check(len(eligible) >= n, "Insufficient auxiliary supply")
        data.extend(eligible[:n])
    check(len({x.key for x in data}) == len(data), "Duplicate base key")
    return data


def batch_order(data, epoch, cfg, hardness):
    """Give every admitted view a slot before cycling or filling with high-margin controls."""
    micro, accum = cfg["micro"], cfg["accum"]
    check(micro == 4 and accum == 8, "Unregistered pairing")
    target = cfg["updates_per_epoch"] * accum
    seed = f"{cfg['seed']}|{epoch}"
    negatives = {v.key for v in data if not v.ex.y}
    if epoch > 1:
        check(set(hardness) == negatives, "Unknown or missing negative margins")
    else:
        check(not hardness, "Epoch one must be uniform")
    cells = []
    for cell in ("D1", "D0", "I1", "I0"):
        items = [v for v in data if v.cell == cell]
        check(0 < len(items) <= target, "Cell capacity")
        slots = list(enumerate(items))
        if cell.endswith("0") and epoch > 1:
            order = sorted(items, key=lambda v: (-hardness[v.key], v.key))
            check(target - len(items) <= len(order), "Hard replay saturation")
            for i, v in enumerate(order[:target-len(items)]):
                slots.append((target + i, replace(v, ex=replace(v.ex, replay=True), repeat="hard")))
        else:
            cycle = 0
            while len(slots) < target:
                cycle += 1
                ordered = sorted(items, key=lambda v: sha(f"{seed}|{cycle}|cycle|{v.key}"))
                for v in ordered[:target-len(slots)]:
                    slots.append((len(slots), replace(v, ex=replace(v.ex, replay=True), repeat="balance")))
        slots.sort(key=lambda p: sha(f"{seed}|{p[0]}|{p[1].key}"))
        cells.append([v for _, v in slots])
    ordered = [v for batch in zip(*cells, strict=True) for v in batch]
    check(len(ordered) == micro * accum * cfg["updates_per_epoch"], "Wrong schedule length")
    return ordered


def records(ordered, epoch, cfg):
    batch = cfg["micro"] * cfg["accum"]
    for i, view in enumerate(ordered):
        yield {**view.record(), "epoch": epoch, "fold": "train",
               "step": (epoch - 1)*cfg["updates_per_epoch"] + 1 + i//batch, "slot": i % batch}
