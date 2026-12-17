"""Export the signed development views solely for the Phase 3 disjointness join."""
from collections import Counter
from pathlib import Path
from psxv2.artifacts import read, sha_path, write
from psxv2.ledger import commitments, load_fold
from psxv2.protocol import FOLDS, sources
from psxv2.screen import linked, parts, norm
from psx25.base import signed, save, config
from .fetch import OUT, STORE, require

TEMP = STORE / "audit"
CACHE = TEMP / "dev_views.json"
RECORD = OUT / "development.json"


def export():
    cfg = config()
    texts, logical, native, groups, keys = set(), set(), set(), set(), set()
    counts = {}
    for fold in FOLDS:
        rows = load_fold(fold, purpose="audit")
        counts[fold] = len(rows)
        for r in rows:
            logical.add(r["id"])
            keys.update(r["sources"])
            groups.update(link for _, link in linked(r))
            if "native" in r and r["native"]:
                native.add(r["native"]["sha256"])
            texts.update(v for v in parts(r) if v.strip())
        print(fold, len(rows), len(texts), flush=True)
        del rows
    require(len(logical) == sum(counts.values()) == 84154, "Missing development rows")
    require(cfg["manifests"] == commitments(), "Development changed")
    pins = sources()
    payload = {"texts": sorted(texts), "groups": sorted(groups | logical),
               "native": sorted(native), "sources": {k: [pins[k]["family"], pins[k]["dataset"]]
                                                      for k in sorted(keys)}}
    key = write(CACHE, payload)
    forms = {norm(t) for t in texts}
    print("short lengths", sorted(Counter(min(len(t.split()), 8) for t in forms).items()),
          "views", len(forms), sum(map(len, forms)))
    info = {"counts": counts, "total": sum(counts.values()), "raw_views": len(texts),
            "indexed_identifiers": len(payload["groups"]), "raw_documents": len(native),
            "sources": payload["sources"], "commitments": commitments(), "cache": key,
            "exporter": sha_path(Path(__file__))}
    if RECORD.is_file():
        require(info == signed(RECORD), "Changed development view projection")
    else:
        save(RECORD, info)
    print("development", sha_path(RECORD))


def verify():
    art = signed(RECORD)
    require(art["commitments"] == commitments() and art["cache"] == sha_path(CACHE)
            and art["total"] == 84154, "Development views do not match signed commitments")
    return read(CACHE)


if __name__ == "__main__":
    export()
