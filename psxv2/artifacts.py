"""Content-addressed v2 artifacts. Files are committed to disk before their digest."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "v2_artifacts"
REPORTS = ROOT / "reports" / "v2"
CONFIGS = ROOT / "configs" / "v2"


def sha_path(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def sha(data: str | bytes) -> str:
    return hashlib.sha256(data.encode("utf8") if isinstance(data, str) else data).hexdigest()


def canonical(record: Any) -> bytes:
    import rfc8785
    return rfc8785.dumps(record)


def read(path: Path) -> Any:
    return json.loads(path.read_bytes())


def atomic(path: Path, buf: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("wb", dir=path.parent, delete=False) as tmp:
        tmp.write(buf)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


def write(path: Path, record: Any) -> str:
    buf = (json.dumps(record, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      indent=2) + "\n").encode()
    atomic(path, buf)
    return sha(buf)


def manifest(folder: Path) -> dict[str, str]:
    return {p.relative_to(folder).as_posix(): sha_path(p)
            for p in sorted(folder.rglob("*")) if p.is_file()}


def verify(folder: Path, expected: dict[str, str]) -> None:
    if not expected or not folder.is_dir() or folder.is_symlink():
        raise ValueError("Empty or missing artifact")
    paths = list(folder.rglob("*"))
    if any(p.is_symlink() for p in paths) or manifest(folder) != expected:
        raise ValueError(f"Artifact checksum mismatch: {folder}")


def model_root(alias: str) -> Path:
    pins = read(CONFIGS / "models.json")[alias]
    location = LOCAL / "models" / alias
    receipt = read(REPORTS / "models" / f"{alias}.json")
    if (receipt["revision"] != pins["revision"] or receipt["repo"] != pins["repo"]
            or set(receipt["sha256"]) != set(pins["files"])
            or receipt["sha256"][pins["files"][-1]] != pins["weights_sha256"]):
        raise ValueError("Model provenance mismatch")
    verify(location, receipt["sha256"])
    return location
