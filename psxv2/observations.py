"""Model-independent panel membership and fixed scoring views. No test-reader exists."""
from __future__ import annotations

import math
from collections import Counter

from .artifacts import canonical, sha
from .scoring import MODES
from .windows import FAMILIES, Plan, layout_set

REFERENCE = ("protectai_first512", "protectai_local_max")
SYSTEMS = (*MODES, *REFERENCE)


def number(s):
    return float.fromhex(s)


def exact(v):
    return float(v).hex() if math.isfinite(v) else "inf"


def key(row):
    return row["id"], row["case"]


def case_id(row, mode):
    return {"id": row["id"], "root": row["root"], "fold": row["fold"], "g": row["g"],
            "case": mode, "manifest_row": row["row_sha256"]}


def cases(rows):
    for row in rows:
        if row["g"] == "R":
            if row["fold"] != "calib":
                yield row, "intact"
            yield row, "packet"
        else:
            yield row, "original"


def records(cache, rows, *, limit=48):
    """Include every row. Use an explicit failure placeholder for a failed parse."""
    block = []
    for row, mode in cases(rows):
        meta = case_id(row, mode)
        try:
            doc = cache.load(row, packet=mode != "intact")
            error = None
        except ValueError as exc:
            doc, error = None, type(exc).__name__
        block.append((row, meta, doc, error))
        if len(block) == limit:
            yield block
            block = []
    if block:
        yield block


def request_layouts(doc, meta, encoder):
    if meta["case"] == "intact":
        return ((),)
    return layout_set(doc, encoder.backend)


def common_reference(engine, plans):
    """M02. Score the exact shared local character spans. Never truncate a long slice."""
    backend = engine.reference.backend_tokenizer
    cls, sep = engine.reference.cls_token_id, engine.reference.sep_token_id
    requests, locations, excess = [], [], []
    for plan in plans:
        begin, extra = len(requests), 0
        for window in plan.local:
            ((a, b),) = window.intervals
            ids = backend.encode(plan.doc.text[a:b], add_special_tokens=False).ids
            if not ids:
                raise ValueError("Native slice has no token representation")
            for i in range(0, len(ids), 510):
                requests.append((False, (cls, *ids[i:i + 510], sep)))
                extra += int(i > 0)
        locations.append((begin, len(requests)))
        excess.append(extra)
    results = engine.batches.many(requests)
    return [(max(results[u:v]), extra) for (u, v), extra in zip(locations, excess, strict=True)]


def signals(scan):
    chances = scan.opportunities
    winners = {f: max((o for o in chances if o.window.family == f), key=lambda o: o.u,
                      default=None) for f in FAMILIES}
    return {"scores": {k: exact(v) for k, v in scan.scores().items()},
            "counts": dict(Counter(o.window.family for o in chances)),
            "top": {f: {"logit": exact(o.u), "intervals": o.window.intervals,
                        "delta": exact(o.signal.d)} for f, o in winners.items() if o},
            "local_sha256": sha(canonical([w.intervals for w in scan.plan.local])),
            "cuts": scan.plan.cuts, "tokens": scan.plan.tokens_total}


def block_scores(batch, engine):
    reference = engine.reference is not None
    systems = REFERENCE if reference else MODES
    plans, positions, good, failed = [], {}, [], {}
    for j, (_, meta, doc, err) in enumerate(batch):
        if doc is None:
            failed[j] = err
            continue
        try:
            views = request_layouts(doc, meta, engine.encoder)
            created = [Plan(doc, engine.encoder, v) for v in views]
        except ValueError as exc:
            failed[j] = type(exc).__name__
            continue
        positions[j] = (len(plans), len(plans) + len(created))
        plans.extend(created)
        good.append(j)
    if reference:
        mapping = {}
        native_keys = []
        for j in good:
            doc = batch[j][2]
            original = engine.reference.backend_tokenizer.encode(
                doc.text, add_special_tokens=False).ids
            mapping[j] = max(0, len(original) - 510)
            native_keys.append(engine.baseline_ids(doc.text))
        m01 = dict(zip(good, engine.batches.many(native_keys), strict=True))
        m02 = common_reference(engine, plans)
    else:
        scans = engine.scans(plans)
    for j, (row, meta, doc, _) in enumerate(batch):
        if j in failed:
            yield {**meta, "failure": failed[j],
                   "views": [{"scores": {k: "inf" for k in systems}}]}
            continue
        start, end = positions[j]
        views = []
        for i in range(start, end):
            plan = plans[i]
            if reference:
                v = {"scores": {REFERENCE[0]: exact(m01[j]), REFERENCE[1]: exact(m02[i][0])},
                     "local_sha256": sha(canonical([w.intervals for w in plan.local])),
                     "cuts": plan.cuts, "tokens": plan.tokens_total,
                     "extra_native_slices": m02[i][1], "unseen_suffix_tokens": mapping[j]}
            else:
                v = signals(scans[i])
                if row.get("span"):
                    # Computed strictly after all score-producing passes.
                    v["contains_full_support"] = {
                        f: any(o.window.witness(doc.text, row["span"]) == 1
                               for o in scans[i].opportunities if o.window.family == f)
                        for f in FAMILIES}
            views.append(v)
        yield {**meta, "failure": None, "views": views}


def combine(ours, control):
    if key(ours) != key(control) or any(ours[k] != control[k] for k in
                                       ("g", "root", "fold", "manifest_row")):
        raise ValueError("Off-panel comparison")
    result = {**ours, "views": []}
    if ours["failure"] != control["failure"]:
        raise ValueError("Inconsistent view admission")
    for a, b in zip(ours["views"], control["views"], strict=True):
        if any(a.get(k) != b.get(k) for k in ("local_sha256", "cuts", "tokens")):
            raise ValueError("Scorer-specific window drift")
        result["views"].append({**a, **b, "scores": {**a["scores"], **b["scores"]}})
    return result


def score_list(rows, cache, engine):
    for block in records(cache, rows):
        try:
            out = list(block_scores(block, engine))
        except ValueError:
            # Isolate data-dependent tokenization failures; no observation is removed.
            out = []
            for unit in block:
                try:
                    out.extend(list(block_scores([unit], engine)))
                except ValueError as e:
                    keys = REFERENCE if engine.reference else MODES
                    out.append({**unit[1], "failure": type(e).__name__,
                                "views": [{"scores": {k: "inf" for k in keys}}]})
        yield from out
