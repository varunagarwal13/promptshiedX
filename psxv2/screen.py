"""Root-level overlap audit. All fit, calibration and audit operations are development-only.

All checks include short inputs and split payloads. A single common eight-word
tuple forces exclusion, even if the tuple looks like boilerplate. Recurrent
tuples are reported separately. MinHash is never the only retrieval method.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np
from rapidfuzz import process
from rapidfuzz.distance import Levenshtein
from scipy.sparse import csr_matrix

from .artifacts import sha
from .protocol import FOLDS, Fold, Group


def norm(text: str) -> str:
    clean = "".join(c for c in unicodedata.normalize("NFKC", text)
                    if unicodedata.category(c) not in ("Cf", "Cs"))
    return " ".join(clean.casefold().split())


def variants(text: str) -> tuple[str, ...]:
    legacy = " ".join(text.lower().split())
    canonical = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
    return tuple(sorted({legacy, canonical, norm(text)} - {""}))


def shingles(text: str, kind: str) -> set[str]:
    if kind == "char":
        return {text[i:i + 5] for i in range(len(text) - 4)}
    size = {"word": 3, "eight": 8}[kind]
    tokens = text.split()
    return {" ".join(tokens[i:i + size]) for i in range(len(tokens) - size + 1)}


def parts(row: dict):
    yield row["text"]
    for key in ("host", "payload", "original", "visible"):
        if row.get(key):
            yield row[key]
    yield from row.get("views", ())
    # Boundaries are real cuts through the text. Compare the delivered
    # fragments individually as well as their complete document.
    cuts = [0, *row.get("cuts", ()), len(row["text"])]
    for a, b in zip(cuts, cuts[1:]):
        if b > a and len(cuts) > 2:
            yield row["text"][a:b]


def linked(row):
    for key in ("document", "task_id", "root", "attack_seed", "template_id"):
        if row.get(key):
            yield ("document" if key == "document" else "ancestor", row[key])
    for parent in row.get("parents", ()):
        yield "ancestor", parent


def validate(row: dict, pins: dict):
    Fold(row["fold"])
    Group(row["g"])
    if type(row["y"]) is not int or row["y"] not in (0, 1):
        raise ValueError("Label error")
    if row["fold"] == "calib" and row["y"]:
        raise ValueError("Calibration must be benign")
    if not all(row.get(k) for k in ("id", "root", "document", "sources")) or not norm(row["text"]):
        raise ValueError("Unidentified root or empty text")
    if any(pins[n]["split"] != row["fold"] for n in row["sources"]):
        raise ValueError("Source family assigned to wrong partition")
    cuts = row.get("cuts", [])
    if sorted(set(cuts)) != cuts or any(c <= 0 or c >= len(row["text"]) for c in cuts):
        raise ValueError("Invalid cuts")
    if row.get("augmented") and row["fold"] != "train":
        raise ValueError("Augmentation outside training")
    if row.get("span"):
        a, b = row["span"]
        if not (0 <= a < b <= len(row["text"])) or row["text"][a:b] != row.get("payload"):
            raise ValueError("Invalid gold support")
        if row.get("boundary") and not any(a < c < b for c in cuts):
            raise ValueError("Lost split-boundary support")


def matches(a: set, b: set):
    if not a or not b:
        return False
    c = len(a & b)
    return 5 * c >= 4 * (len(a) + len(b) - c) or 10 * c >= 9 * min(len(a), len(b))


def eight_digest(gram: str) -> bytes:
    """Hash 8 length-prefixed UTF-8 fields. Hit verification still uses the words."""
    parts = tuple(map(str.encode, gram.split(" ")))
    if len(parts) != 8 or not all(parts):
        raise ValueError("Invalid 8-gram")
    return hashlib.sha256(b"".join(len(w).to_bytes(4, "big") + w for w in parts)).digest()


def _stable(gram: str) -> int:
    return int.from_bytes(hashlib.blake2b(gram.encode(), digest_size=8).digest(), "little")


# Fixed approximate min-wise permutations. The complete join below handles
# misses, so this hash family's approximation never determines acceptance.
_rng = np.random.Generator(np.random.PCG64(17))
_a = _rng.bit_generator.random_raw(256) | np.uint64(1)
_b = _rng.bit_generator.random_raw(256)


def bands(values):
    if not len(values):
        return ()
    minima = np.full(256, np.iinfo(np.uint64).max, dtype=np.uint64)
    for start in range(0, len(values), 256):
        perm = values[start:start + 256, None] * _a + _b
        np.minimum(minima, perm.min(axis=0), out=minima)
    return tuple((i, _stable_bytes(v.tobytes())) for i, v in enumerate(minima.reshape(32, 8)))


def _stable_bytes(data: bytes):
    return hashlib.blake2b(data, digest_size=12).digest()


def _hashed(text: str, kind: str):
    grams = shingles(text, kind)
    return np.fromiter((_stable(s) for s in grams), dtype=np.uint64, count=len(grams))


def _matrix(values):
    """CountSketch without signs. Hash collisions can only increase a dot product."""
    n = np.array([len(a) for a in values], dtype=np.int32)
    offsets = np.cumsum(np.r_[0, n], dtype=np.int64)
    ids = (np.concatenate(values) & ((1 << 19) - 1)).astype(np.int32)
    counts = csr_matrix((np.ones(len(ids), dtype=np.int32), ids, offsets),
                        shape=(len(values), 1 << 19))
    counts.sum_duplicates()
    return counts, n


def near_hits(earlier, current, kind: str, stats: Counter):
    """Get later-view indices that fail Jaccard or containment.

    A qualifying pair must have intersection >= 0.8 * smaller size.
    A positive-count bucket dot product upper-bounds that intersection
    even on hash collision. Verify on original shingle strings.
    """
    if not earlier or not current:
        return set()
    left = [_hashed(t, kind) for t in earlier]
    matrix, lengths = _matrix(left)
    trans = matrix.transpose().tocsr()
    del matrix
    bucket_index = defaultdict(list)
    for j, values in enumerate(left):
        for key in bands(values):
            bucket_index[key].append(j)
    del left
    hits = set()
    for offset in range(0, len(current), 256):
        subset = current[offset:offset + 256]
        values = [_hashed(t, kind) for t in subset]
        mat, sz = _matrix(values)
        overlap = mat @ trans
        for k, array in enumerate(values):
            if not len(array):
                continue
            lsh = {j for key in bands(array) for j in bucket_index.get(key, ())}
            start, stop = overlap.indptr[k:k + 2]
            idx, dot = overlap.indices[start:stop], overlap.data[start:stop]
            fallback = idx[5 * dot >= 4 * np.minimum(sz[k], lengths[idx])]
            candidates = sorted(lsh.union(fallback.tolist()))
            stats[kind + "_lsh_candidates"] += len(lsh)
            stats[kind + "_exact_candidates"] += len(candidates)
            if candidates:
                truth = shingles(subset[k], kind)
                for j in candidates:
                    if matches(truth, shingles(earlier[j], kind)):
                        stats[kind + ("_minhash_hit" if j in lsh else "_fallback_hit")] += 1
                        hits.add(k + offset)
                        break
    return hits


def short_hits(earlier, current):
    """All normalized character edit comparisons involving a short text.

    A similarity of .85 requires min length >= .85 * max length. Grouping
    by length avoids quadratic comparisons against long documents.
    """
    hits = set()
    for left_short, right_short in ((True, False), (False, True), (True, True)):
        earlier_by_len, current_by_len = defaultdict(list), defaultdict(list)
        for t in earlier:
            if (len(t.split()) < 8) == left_short:
                earlier_by_len[len(t)].append(t)
        for i, t in enumerate(current):
            if (len(t.split()) < 8) == right_short:
                current_by_len[len(t)].append(i)
        for size, ids in current_by_len.items():
            pool = [t for n, texts in earlier_by_len.items()
                    if 20 * min(n, size) >= 17 * max(n, size) for t in texts]
            if not pool:
                continue
            for j in ids:
                if j not in hits and process.extractOne(
                        current[j], pool, scorer=Levenshtein.normalized_similarity,
                        score_cutoff=.85) is not None:
                    hits.add(j)
    return hits

def screen(rows: list[dict], pins: dict, token_keys=None, *, audit=False):
    """Whole-component removal in predetermined priority, then independent verification.

    A source, document or template overlap rejects the entire allocation.
    For text overlap we quarantine the later connected ancestry component.
    """
    by_fold = defaultdict(list)
    family_seen, groups_seen, ids = {}, {}, set()
    for row in rows:
        validate(row, pins)
        fold = row["fold"]
        if row["id"] in ids:
            raise ValueError("Duplicate row IDs")
        ids.add(row["id"])
        for key in row["sources"]:
            for identity in (pins[key]["family"], pins[key]["dataset"]):
                if family_seen.setdefault(identity, fold) != fold:
                    raise ValueError("Source overlap")
        for key in linked(row):
            if groups_seen.setdefault(key, fold) != fold:
                raise ValueError("Document or ancestor overlap")
        by_fold[fold].append(row)
    prior_text, prior_grams, prior_tokens = [], {}, set()
    prior_forms = []
    repeated, seen_exact, seen_norm = set(), set(), set()
    results = {}
    kept, excluded = [], []
    for pos, fold in enumerate(FOLDS):
        group = sorted(by_fold[fold], key=lambda r: r["id"])
        if not group:
            continue
        stats, reasons = Counter(), defaultdict(set)
        owner, all_text = defaultdict(set), {}
        parent = {}

        def root(r):
            parent.setdefault(r, r)
            while r != parent[r]:
                parent[r] = parent[parent[r]]
                r = parent[r]
            return r

        for row in group:
            ident = row["root"]
            for _, link in linked(row):
                parent[root(link)] = root(ident)
            for value in set(parts(row)):
                if not value.strip():
                    continue
                owner[value].add(ident)
        candidates = []
        for raw, owners in owner.items():
            variants_ = variants(raw)
            if not variants_:
                continue
            all_text[raw] = variants_
            if raw in seen_exact:
                for key in owners:
                    reasons[key].add("exact")
            if any(t in seen_norm for t in variants_):
                for key in owners:
                    reasons[key].add("normalized")
            if prior_grams:
                any_hits = set()
                all_tuples = {s for v in variants_ for s in shingles(v, "eight")}
                for gram in all_tuples:
                    digest = eight_digest(gram)
                    if digest in prior_grams:
                        prior = prior_forms[prior_grams[digest]]
                        if gram not in shingles(prior, "eight"):
                            raise RuntimeError("8-gram digest collision")
                        any_hits.add(digest)
                if any_hits:
                    stats["shared_8gram_occurrences"] += len(any_hits)
                    stats["largest_intersection"] = max(stats["largest_intersection"], len(any_hits))
                    stats["max_view_containment"] = max(
                        stats["max_view_containment"], len(any_hits) / len(all_tuples))
                    for key in owners:
                        reasons[key].add("eight")
                    if any_hits & repeated:
                        stats["repeated_8gram_conflicts"] += 1
            if token_keys and prior_tokens and any(k in prior_tokens for k in token_keys(raw)):
                for key in owners:
                    reasons[key].add("token")
            if any(k not in reasons for k in owners):
                candidates.append(raw)
        stats["input_rows"] = len(group)
        stats["distinct_views"] = len(owner)
        if prior_text and candidates:
            norms = [norm(t) for t in candidates]
            for kind in ("word", "char"):
                for j in near_hits(prior_text, norms, kind, stats):
                    for key in owner[candidates[j]]:
                        reasons[key].add("near_" + kind)
            for j in short_hits(prior_text, norms):
                for key in owner[candidates[j]]:
                    reasons[key].add("short")
        rejected = defaultdict(set)
        for key, why in reasons.items():
            rejected[root(key)].update(why)
        accepted = []
        for r in group:
            bad = rejected.get(root(r["root"]))
            if bad:
                if audit:
                    raise ValueError(f"Cross-fold overlap {r['id']}: {sorted(bad)}")
                excluded.append({"fold": fold, "id": r["id"], "reasons": sorted(bad)})
                stats["excluded_rows"] += 1
                for cause in bad:
                    stats["rows_" + cause] += 1
            else:
                accepted.append(r)
        stats["kept_rows"] = len(accepted)
        if not accepted:
            raise ValueError("A fold became empty")
        if pos < len(FOLDS) - 1:
            for raw, forms in all_text.items():
                if not any(root(k) not in rejected for k in owner[raw]):
                    continue
                seen_exact.add(raw)
                seen_norm.update(forms)
                prior_text.append(norm(raw))
                for v in forms:
                    index = len(prior_forms)
                    prior_forms.append(v)
                    for gram in shingles(v, "eight"):
                        digest = eight_digest(gram)
                        if digest in prior_grams:
                            repeated.add(digest)
                        else:
                            prior_grams[digest] = index
                if token_keys:
                    prior_tokens.update(token_keys(raw))
            prior_text = sorted(set(prior_text))
        results[fold] = dict(stats)
        kept.extend(accepted)
        print("audit" if audit else "screen", fold, dict(stats), flush=True)
    return kept, excluded, results
