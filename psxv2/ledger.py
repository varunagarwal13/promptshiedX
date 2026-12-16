"""Signed, local development manifests. This module cannot address a test split."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import unicodedata
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from .artifacts import CONFIGS, LOCAL, REPORTS, ROOT, canonical, read, sha, sha_path, write
from .native import POLICY, TASK, render
from .protocol import (FOLDS, Fold, merkle, preregistration, sign_local, sources, split_path,
                       verify_local)
from .screen import validate

SPLITS = REPORTS / "splits"


def code_identity(modules):
    return {name: sha_path(ROOT / "psxv2" / f"{name}.py") for name in modules}


def native_path(fold):
    return split_path(fold).with_suffix(".bin")


def ledger_path(fold):
    return SPLITS / (Fold(fold).value + ".json")


def jsonlines(path):
    with path.open("rb") as handle:
        for buf in handle:
            if not buf.endswith(b"\n"):
                raise ValueError("Incomplete record")
            yield json.loads(buf)


def write_lines(path, items):
    path.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    count = 0
    with NamedTemporaryFile("wb", dir=path.parent, delete=False) as tmp:
        for row in items:
            buf = canonical(row) + b"\n"
            tmp.write(buf)
            digest.update(buf)
            count += 1
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)
    return {"count": count, "sha256": digest.hexdigest()}


def summary(rows):
    by = Counter(f"{r['g']}_{r['y']}" for r in rows)
    return {"rows": len(rows), "distinct_roots": len({r["root"] for r in rows}),
            "source_rows": dict(Counter(s for row in rows for s in row["sources"])),
            "groups": dict(by), "boundary_positives": sum(bool(r.get("boundary")) for r in rows),
            "packet_negatives": sum(bool(r.get("cuts")) and r["y"] == 0 for r in rows),
            "training_variants": sum(bool(r.get("augmented")) for r in rows)}


def materialize(fold, rows, source_digest, *, replay=False):
    name = Fold(fold).value
    location, blobs = split_path(fold), native_path(fold)
    location.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted((dict(x) for x in rows if x["fold"] == name),
                  key=lambda x: (x["root"], x["id"]))
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Invalid split size")
    if name == "calib" and len({r["root"] for r in rows}) != len(rows):
        raise ValueError("More than one calibration observation per original")
    native_digest = hashlib.sha256()
    offset = 0
    stream = None if replay else NamedTemporaryFile("wb", dir=blobs.parent, delete=False)
    try:
        for row in rows:
            if row["g"] in {"P", "H"}:
                raw = render(row["text"], row["g"])
                row["native"] = {"offset": offset, "length": len(raw), "sha256": sha(raw)}
                native_digest.update(raw)
                if stream is not None:
                    stream.write(raw)
                offset += len(raw)
            row["policy_sha256"] = POLICY
            row["task_sha256"] = sha(TASK)
            row["consumer_sha256"] = sha(row["text"])
            row["schema_version"] = 1
            row["row_sha256"] = sha(canonical(row))
    finally:
        if stream is not None:
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
    if stream is not None:
        os.replace(stream.name, blobs)
    info = {"fold": name, "source_receipt": source_digest,
            "source_plan_sha256": sha_path(CONFIGS / "sources.json"),
            "registry_sha256": preregistration()["sha256"], "merkle": merkle(rows),
            "summary": summary(rows), "native_sha256": native_digest.hexdigest(),
            "native_bytes": offset, "python": platform.python_version(),
            "unicode": unicodedata.unidata_version, "scope": "public_engineering_only",
            "confirmatory": False}
    if replay:
        h = hashlib.sha256()
        for row in rows:
            h.update(canonical(row) + b"\n")
        info["sha256"] = h.hexdigest()
        if verify_local(read(ledger_path(fold))) != info:
            raise ValueError(f"Rebuild differs in {name}")
    else:
        info["sha256"] = write_lines(location, rows)["sha256"]
        write(ledger_path(fold), sign_local(info))
    return info


def commitments():
    return {f: sha_path(ledger_path(f)) for f in FOLDS}


def verify_fold(fold):
    f = Fold(fold).value
    receipt = read(ledger_path(f))
    info = verify_local(receipt)
    loc, blobs = split_path(f), native_path(f)
    if (info["fold"] != f or info["registry_sha256"] != preregistration()["sha256"]
            or info["source_receipt"] != sha_path(REPORTS / "sources.json")
            or sha_path(loc) != info["sha256"] or sha_path(blobs) != info["native_sha256"]
            or info["source_plan_sha256"] != sha_path(CONFIGS / "sources.json")
            or info["native_bytes"] != blobs.stat().st_size or info["confirmatory"]):
        raise ValueError("Altered or misassigned development partition")
    return info


def load_fold(fold, *, purpose):
    f = Fold(fold).value
    allowed = {"fit": ("train",), "mine": ("val_fit",), "stack": ("val_fit",),
               "validation": ("val_select",), "audit": FOLDS, "calibrate": ("calib",)}
    if f not in allowed[purpose]:
        raise PermissionError("Purpose and split disagree")
    if purpose == "calibrate":
        frozen = verify_local(read(REPORTS / "selection.json"))
        if frozen["manifests"] != commitments() or not frozen["frozen"]:
            raise PermissionError("Admit the validation lock before calibration")
    info = verify_fold(f)
    pins = sources()
    rows = list(jsonlines(split_path(f)))
    if not rows or info["summary"] != summary(rows) or merkle(rows) != info["merkle"]:
        raise ValueError("Manifest count or Merkle mismatch")
    for r in rows:
        validate(r, pins)
        digest = r.pop("row_sha256")
        if (r["fold"] != f or r["consumer_sha256"] != sha(r["text"])
                or digest != sha(canonical(r)) or r["policy_sha256"] != POLICY
                or r["task_sha256"] != sha(TASK)):
            raise ValueError("Invalid signed record")
        r["row_sha256"] = digest
    return rows
