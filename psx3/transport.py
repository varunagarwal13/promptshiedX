"""Deterministic streams, private IR and public label/evidence ledgers."""
from __future__ import annotations

import gzip
import json
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from psxv2.artifacts import sha_path
from psxv2.ir import Atom, Document
from psxv2.native import POLICY, TASK
from .fetch import require


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                       allow_nan=False)+"\n").encode()


def rows(path):
    with gzip.open(path, "rb") as stream:
        for line in stream:
            yield json.loads(line)


@contextmanager
def output(path, *, compressed=False):
    """Install only complete streams. Refuse to replace different immutable bytes."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("wb", dir=path.parent, delete=False) as f:
        if compressed:
            with gzip.GzipFile(fileobj=f, mode="wb", filename="", mtime=0, compresslevel=4) as gz:
                yield gz
        else:
            yield f
        f.flush()
        os.fsync(f.fileno())
    other = Path(f.name)
    if path.exists():
        require(sha_path(other) == sha_path(path), "Replay mismatch " + path.name)
        other.unlink()
    else:
        os.rename(other, path)


def save_rows(path, data):
    count = 0
    with output(path, compressed=True) as f:
        for row in data:
            f.write(encode(row))
            count += 1
    return {"count": count, "sha256": sha_path(path)}


def unpack(data):
    if data is None:
        return None
    fields = []
    for v in data["atoms"]:
        fields.append(Atom(**{**v, "reasons": tuple(v["reasons"])}))
    require(data["task"] == TASK and data["policy_hash"] == POLICY, "Task mismatch")
    doc = Document(**{**data, "atoms": tuple(fields), "cuts": tuple(data["cuts"]),
                      "failures": tuple(data["failures"])})
    doc.validate()
    return doc


def append_bytes(stream, content):
    from psxv2.artifacts import sha
    loc = stream.tell()
    stream.write(content)
    return [loc, len(content), sha(content)]


def checked_bytes(stream, ref):
    from psxv2.artifacts import sha
    pos, n, key = ref
    stream.seek(pos)
    raw = stream.read(n)
    require(len(raw) == n and sha(raw) == key, "Wrong partition or changed record")
    return raw
