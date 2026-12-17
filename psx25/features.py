"""Window-level evidence. All inputs to these functions are documents or plans."""
from __future__ import annotations

import math
from collections import Counter

from psxv2.artifacts import canonical, sha
from psxv2.observations import exact, request_layouts
from psxv2.risk import length_adjusted
from psxv2.windows import Plan, starts

from .base import check
from .surfaces import scopes


def windows(plan, text, reference):
    """Fully cover a literal auxiliary span. No implicit model truncation."""
    baseline = reference is not None
    backend = reference.backend_tokenizer if baseline else plan.encoder.backend
    ids = backend.encode(text, add_special_tokens=False).ids
    if baseline:
        before, after = (reference.cls_token_id,), reference.sep_token_id
        route, size = False, 510
    else:
        before, after = plan.prefix, plan.encoder.sep
        route, size = plan.indirect, 192
    for j in starts(len(ids), size, size//2):
        yield route, (*before, *ids[j:j+size], after)


def surface_features(engine, plans):
    """Bind the same quote and clause spans to each encoder, with separate local controls."""
    requests, index, order = [], {}, []
    for p in plans:
        keys = []
        for cuts in ((), p.cuts):
            key = id(p.doc), cuts
            keys.append(key)
            if key not in index:
                s = scopes(p.doc.text, cuts)
                start = len(requests)
                for left, right in s.spans:
                    requests.extend(windows(p, p.doc.text[left:right], engine.reference))
                index[key] = (s, start, len(requests))
        order.append(keys)
    logits = engine.batches.many(requests)
    results = {}
    for key, (s, a, b) in index.items():
        results[key] = {"signature": s.signature, "flags": list(s.flags), "spans": len(s.spans),
                        "offered": s.offered, "windows": b-a,
                        "lme": exact(length_adjusted(logits[a:b])) if b > a else None,
                        "peak": exact(max(logits[a:b])) if b > a else None}
    return [(results[k], results[j]) for k, j in order]


def ordered_local(engine, plans):
    """A contiguous, literal reading-order pass. Excluded from the local ablation."""
    requests, index = [], {}
    for p in plans:
        key = id(p.doc)
        if not p.cuts or key in index:
            continue
        plain = Plan(p.doc, p.encoder, ())
        start = len(requests)
        requests.extend((plain.indirect, plain.ids(w)) for w in plain.local)
        index[key] = start, len(requests)
    values = engine.batches.many(requests)
    return {key: length_adjusted(values[a:b]) for key, (a, b) in index.items()}


def joint_gain(h, delta):
    """Positive improvement over both isolates, discounted when the joint itself looks benign."""
    return math.log1p(max(0., delta)/2) * (1. + math.tanh(h/2)) / 2


def primary(scan, aligned):
    raw = scan.scores()
    loc = [o.signal for o in scan.opportunities if o.signal.family == "local"]
    joint = [o.signal for o in scan.opportunities if o.signal.family == "boundary"]
    check(loc and all(len(s.structural) == 26 for s in loc), "Missing parser evidence")
    # Element positions are pinned by psxv2.stack.structure. Use maxima on
    # local atoms even in the full mode, never learner labels or gold spans.
    hidden = max(s.structural[j] for s in loc for j in (0, 5, 7))
    discrepancy = max(s.structural[j] for s in loc for j in (1, 2, 3, 4, 6, 9, 11))
    check(0 <= hidden <= 1 and 0 <= discrepancy <= 1, "Bad parser signal")
    key = id(scan.plan.doc)
    matched = aligned[key] if scan.plan.cuts else raw["local"]
    val = {"main": raw["normalized"], "local": raw["local"], "aligned": matched,
           "gain": max((joint_gain(s.h, s.d) for s in joint), default=0.),
           "hidden": hidden, "discrepancy": discrepancy}
    check(all(math.isfinite(x) for x in val.values()), "Invalid evidence")
    return {**{k: exact(x) for k, x in val.items()},
            "pairs": [[exact(s.h), exact(s.d)] for s in joint],
            "counts": dict(Counter(o.signal.family for o in scan.opportunities))}


def view_block(engine, plans):
    name = "modern" if engine.reference is None else "specialist"
    if name == "modern":
        scans = engine.scans(plans)
        aligned = ordered_local(engine, plans)
    output = []
    for j, (p, (full, within)) in enumerate(zip(plans, surface_features(engine, plans), strict=True)):
        sig = {"full": full, "within": within}
        if name == "modern":
            sig.update(primary(scans[j], aligned))
        output.append({"scores": {}, name: sig, "cuts": list(p.cuts), "tokens": p.tokens_total,
                       "local_sha256": sha(canonical([w.intervals for w in p.local]))})
    return output


def score_block(block, engine):
    """Plan all admitted layouts, then produce logits without reading any label."""
    plans, addresses = [], []
    for _, meta, doc, error in block:
        start = len(plans)
        if doc is not None:
            try:
                created = [Plan(doc, engine.encoder, cuts)
                           for cuts in request_layouts(doc, meta, engine.encoder)]
                plans.extend(created)
            except ValueError as exc:
                error = type(exc).__name__
        addresses.append((start, len(plans), error))
    data = view_block(engine, plans)
    for (_, meta, _, _), (u, v, error) in zip(block, addresses, strict=True):
        if error:
            yield {**meta, "failure": error, "views": [{"scores": {}}]}
        else:
            check(v > u, "Missing planned view")
            yield {**meta, "failure": None, "views": data[u:v]}


def observed(rows, cache, engine):
    from psxv2.observations import records
    for block in records(cache, rows):
        # An unexpected model or auxiliary-view error stops evidence creation.
        # Registered ingestion failures instead remain on every denominator.
        yield from score_block(block, engine)
