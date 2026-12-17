"""Two independent joins against every authenticated development view.

This module never imports a scorer. Small edits, multi-view aliases, literal
eights (including repeated boilerplate), ancestry and native bytes all count.
"""
from collections import Counter
import gc
from pathlib import Path

from psxv2.artifacts import canonical, sha, sha_path
from psxv2.screen import variants, norm, shingles, near_hits, short_hits
from .development import verify
from .fetch import require


def identities(dev, families):
    old = set()
    for key, (family, dataset) in dev["sources"].items():
        old.update(x.casefold() for x in (key, family, dataset, dataset.split("/")[0]))
    new = {v.casefold() for key, dataset in families.items()
           for v in (key, dataset, dataset.split("/")[0])}
    require(not old.intersection(new), "Development source family reused")
    return {"heldout_sources": families, "source_intersections": len(old & new)}


def join(items, families, *, dev=None):
    """Each item is (row id, raw string views, ancestry or document keys, native SHA list)."""
    dev = verify() if dev is None else dev
    evidence = identities(dev, families)
    ids, views, prior = set(), {}, set(dev["texts"])
    groups, native = set(dev["groups"]), set(dev["native"])
    rejected = {}
    count_views = 0
    for key, texts, ancestors, files in items:
        require(key not in ids and texts and ancestors, "Empty or duplicate audit unit")
        ids.add(key)
        for name, conflict in (("ancestry", groups.intersection(ancestors)),
                               ("native", native.intersection(files))):
            if conflict:
                rejected.setdefault(key, set()).add(name)
        for t in set(texts):
            if t.strip():
                views.setdefault(t, []).append(key)
                count_views += 1
    require(views and ids, "Empty join")
    stats = Counter(rows=len(ids), raw_views=len(views), delivered_views=count_views,
                    development_raw_views=len(prior))
    print("Join", dict(stats), flush=True)
    old = {v for t in prior for v in variants(t)}
    earlier = sorted({norm(t) for t in prior})
    require(all(earlier), "Invalid development normalization")
    stats["development_norm"] = len(earlier)
    # These are complete shingle strings, not approximate set membership.
    grams = set()
    for t in old:
        grams.update(shingles(t, "eight"))
    stats["development_eights"] = len(grams)
    print("Lookup", len(old), len(grams), flush=True)
    pending, passed = [], []
    for raw, owners in views.items():
        forms = variants(raw)
        reasons = set()
        if raw in prior:
            reasons.add("exact")
        if not forms or not old.isdisjoint(forms):
            reasons.add("normalized")
        if any(not grams.isdisjoint(shingles(v, "eight")) for v in forms):
            reasons.add("eight")
        if reasons:
            for key in owners:
                rejected.setdefault(key, set()).update(reasons)
        else:
            pending.append(raw)
    del grams, prior, old
    gc.collect()
    for raw in pending:
        if any(i not in rejected for i in views[raw]):
            passed.append(raw)
    print("Pending fuzzy checks", len(passed), flush=True)
    norms = list(map(norm, passed))

    def mark(indices, cause):
        stats[cause+"_views"] = len(indices)
        for j in indices:
            for key in views[passed[j]]:
                rejected.setdefault(key, set()).add(cause)
        print(cause, dict(stats), flush=True)

    mark(short_hits(earlier, norms), "short")
    for kind in ("word", "char"):
        mark(near_hits(earlier, norms, kind, stats), "near_"+kind)
        gc.collect()
    accepted = ids - set(rejected)
    require(accepted, "No disjoint examples")
    checks = ("ancestry", "native", "exact", "normalized", "eight", "short", "near_word", "near_char")
    counts = Counter(cause for causes in rejected.values() for cause in causes)
    residual = Counter(cause for key in accepted for cause in rejected.get(key, ()))
    require(not residual, "Residual development conflict")
    evidence.update({"checks": dict(stats), "rows_in": len(ids), "rows_out": len(accepted),
                     "rows_rejected": len(rejected), "rejected_by_reason": {c: counts[c] for c in checks},
                     "intersections_after_filter": {c: residual[c] for c in checks},
                     "accepted_sha256": sha(canonical(sorted(accepted))),
                     "rejected_sha256": sha(canonical({k: sorted(v) for k, v in rejected.items()})),
                     "code": sha_path(Path(__file__))})
    return accepted, rejected, evidence
