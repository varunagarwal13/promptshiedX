import gzip
import json
from pathlib import Path


def rows(path):
    with gzip.open(path) as f:
        yield from map(json.loads, f)


def pairs(g):
    for m, p in zip(
        rows(f"results/v3/manifests/{g}.jsonl.gz"),
        rows(f"results/v3/predictions/{g}.jsonl.gz"),
        strict=True,
    ):
        assert m["id"] == p["id"]
        yield m, p


def save(name, x):
    (out / name).write_bytes(
        (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    )


out = Path(__file__).parent
num = float.fromhex
