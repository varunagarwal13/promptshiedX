"""Read-only cross-fold checks against the committed development partitions."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

from .artifacts import CONFIGS, LOCAL, REPORTS, canonical, model_root, read, sha, sha_path, write
from .ledger import commitments, load_fold, native_path, verify_fold
from .protocol import FOLDS, quarantine, sign_local, sources
from .screen import eight_digest, linked, norm, parts, screen, shingles, variants


class TokenKeys:
    """Compare complete, unpadded model tokenizations plus actual truncated native input."""
    def __init__(self, names=None):
        from .backbone import tokenizer
        from .windows import LiteralBackend
        self.backends = {}
        self.receipts = {}
        for alias in names or read(CONFIGS / "models.json"):
            tok = tokenizer(model_root(alias))
            if not tok.is_fast:
                raise ValueError("Fast offsets required")
            backend = tok.backend_tokenizer
            backend.no_truncation()
            backend.no_padding()
            backend.encode_special_tokens = alias != "protectai"
            digest = sha(backend.to_str())
            self.receipts[alias] = digest
            self.backends[(digest, alias == "protectai")] = (
                backend if alias == "protectai" else LiteralBackend(tok))

    def __call__(self, text):
        for (revision, frozen), backend in self.backends.items():
            tokens = backend.encode(text, add_special_tokens=False).ids
            if tokens:
                buf = bytes.fromhex(revision) + np.asarray(tokens, dtype="<i4").tobytes()
                yield sha(buf)
                if frozen and len(tokens) > 510:
                    yield sha(buf[:32 + 4 * 510])


def component_profile(rows):
    """Report component sizes from exact, ancestor and contiguous-8 links within a fold.

    This diagnostic exposes the cost of throwing away entire source components.
    It is distinct from the exhaustive cross-fold proximity test.
    """
    parents, sizes, indices = {}, {}, {}

    def get(x):
        if x not in parents:
            parents[x], sizes[x] = x, 1
        while parents[x] != x:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    def union(a, b):
        a, b = get(a), get(b)
        if a == b:
            return
        if sizes[a] < sizes[b]:
            a, b = b, a
        parents[b] = a
        sizes[a] += sizes[b]

    def add(key, ident):
        known = indices.setdefault(key, ident)
        if known != ident:
            union(known, ident)

    for r in rows:
        ident = r["root"]
        get(ident)
        for _, link in linked(r):
            add(("lineage", link), ident)
        for raw in set(parts(r)):
            for text in variants(raw):
                add(("exact", sha(text)), ident)
                for gram in shingles(text, "eight"):
                    add(eight_digest(gram), ident)
    membership = Counter(get(x) for x in parents)
    return {"roots": len(parents), "components": len(membership),
            "largest_roots": max(membership.values(), default=0),
            "non_singletons": sum(v > 1 for v in membership.values()),
            "links": ["ancestry", "normalized", "eight"]}


def inventory(rows, pins):
    values = defaultdict(set)
    names = ("family", "dataset", "publisher", "document", "ancestry", "native_sha256",
             "byte_exact", "normalized", "row", "root")
    for row in rows:
        values["row"].add(row["id"])
        values["root"].add(row["root"])
        values["document"].add(row["document"])
        for _, link in linked(row):
            values["ancestry"].add(link)
        for k in row["sources"]:
            pin = pins[k]
            values["family"].add(pin["family"].casefold())
            values["dataset"].add(pin["dataset"].casefold())
            values["publisher"].add(pin["dataset"].split("/")[0].casefold())
        for part in set(parts(row)):
            if part.strip():
                values["byte_exact"].add(sha(part))
                values["normalized"].update(sha(t) for t in variants(part))
        if row.get("native"):
            values["native_sha256"].add(row["native"]["sha256"])
    return {k: values[k] for k in names}


def check_native_bytes(rows, fold):
    ptr, count = 0, 0
    with native_path(fold).open("rb") as handle:
        for row in rows:
            if row["g"] not in {"P", "H"}:
                continue
            item = row["native"]
            if ptr != item["offset"] or sha(handle.read(item["length"])) != item["sha256"]:
                raise ValueError("Artifact index or byte content mismatch")
            ptr += item["length"]
            count += 1
        if handle.read(1):
            raise ValueError("Unlisted native objects")
    return count


def pairwise(inventories):
    if set(inventories) != set(FOLDS):
        raise ValueError("Incomplete development evidence")
    pairs = {}
    for f, g in combinations(FOLDS, 2):
        hits = {k: len(v.intersection(inventories[g][k])) for k, v in inventories[f].items()}
        if any(hits.values()):
            raise ValueError(f"Intersection {f} to {g}: {hits}")
        pairs[f + "__" + g] = hits
    return pairs


def run():
    pins = sources()
    keys = TokenKeys()
    rows, components, indexes, counts, blobs = [], {}, {}, {}, {}
    manifests = commitments()
    for fold in FOLDS:
        subset = load_fold(fold, purpose="audit")
        counts[fold] = verify_fold(fold)["summary"]
        blobs[fold] = check_native_bytes(subset, fold)
        indexes[fold] = inventory(subset, pins)
        components[fold] = component_profile(subset)
        rows.extend(subset)
        print(fold, components[fold], flush=True)
    intersections = pairwise(indexes)
    del indexes
    validated, rejected, checks = screen(rows, pins, keys, audit=True)
    if (len(validated) != len(rows) or rejected or set(checks) != set(FOLDS)
            or any(not r["kept_rows"] for r in checks.values())):
        raise ValueError("Missing development roots")
    if manifests != commitments():
        raise RuntimeError("Concurrent modification")
    result = {"status": "PASS_DEVELOPMENT_ONLY", "counts": counts, "manifests": manifests,
              "tokenizers": keys.receipts, "tokens_compared": "whole, plus ProtectAI first 510",
              "verified_native_objects": blobs, "component_profile": components,
              "intersections": intersections, "cross_fold_recheck": checks,
              "pooled_cross_fold_hits": {"token": 0, "eight": 0, "char5": 0, "word3": 0,
                                         "edit_short": 0},
              "scope": "all four development partitions, no protected namespaces",
              "quarantine": quarantine(), "confirmed_zero_leakage_all_splits": False,
              "release": False}
    receipt = sign_local(result)
    print("Audit", write(REPORTS / "audit.json", receipt), flush=True)
    return result


if __name__ == "__main__":
    run()
