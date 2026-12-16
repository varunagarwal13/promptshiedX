"""One round of Val-fit-guided replay selection. Only training IDs can be returned."""
from __future__ import annotations

import math

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

from .artifacts import canonical, sha


def select(train_rows, validation_rows, logits, *, per_group=256, queries=128):
    if (not train_rows or not validation_rows or len(validation_rows) != len(logits)
            or any(row["fold"] != "train" or row["y"] for row in train_rows)
            or any(row["fold"] != "val_fit" or row["y"] for row in validation_rows)
            or not all(map(math.isfinite, logits))):
        raise ValueError("Only benign train candidates and benign Val-fit queries")
    if set(r["root"] for r in train_rows) & set(r["root"] for r in validation_rows):
        raise ValueError("Reused mining root")
    # No fit on Val-fit vocabulary, labels or documents. Features are temporary.
    hasher = HashingVectorizer(analyzer="char_wb", ngram_range=(3, 5), n_features=2**19,
                               lowercase=True, norm="l2", dtype=np.float32, alternate_sign=False)
    selected, receipts = [], {}
    for group in ("D", "R"):
        matches = [r for r in train_rows if r["g"] == group]
        queries_order = sorted(((float(z), v) for z, v in zip(logits, validation_rows, strict=True)
                                if v["g"] == group), key=lambda x: (-x[0], x[1]["id"]))[:queries]
        if not matches or not queries_order:
            raise ValueError("Missing route for hard negatives")
        train = hasher.transform([r["text"] for r in matches])
        q = hasher.transform([r["text"] for _, r in queries_order])
        sim = (q @ train.T).toarray()
        # Round robin among the most confusing controls. Stable row order breaks ties.
        priority = np.argsort(-sim, axis=1, kind="stable")
        ids, seen = [], set()
        cap = min(per_group, len(matches))
        for column in range(len(matches)):
            for i in range(len(queries_order)):
                idx = int(priority[i, column])
                r = matches[idx]
                if r["root"] in seen or sim[i, idx] <= 0.:
                    continue
                seen.add(r["root"])
                ids.append(r["id"])
                if len(ids) == cap:
                    break
            if len(ids) == cap:
                break
        if not ids:
            raise RuntimeError("No supported replay neighbor")
        selected.extend(ids)
        receipts[group] = {"candidates": len(matches), "queries": len(queries_order),
                           "query_ids_sha256": sha(canonical([v["id"] for _, v in queries_order])),
                           "query_scores_sha256": sha(canonical([z.hex() for z, _ in queries_order])),
                           "replays": len(ids), "train_ids_sha256": sha(canonical(ids))}
    return selected, receipts
