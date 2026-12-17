"""Final nested integrity seal. Only read explicitly bound evidence and immutable models."""
from __future__ import annotations

import argparse

from psxv2.artifacts import ROOT, sha, sha_path, read, atomic
from psx25.base import signed, save
from psx25.catalog import run as previous
from .fetch import CONF, OUT, STORE, require
from .evidence import check

INDEX = OUT / "SHA256SUMS"
SEAL = OUT / "checksum_receipt.json"
REPORT = ROOT / "EVALUATION_REPORT.md"
ROOTS = (CONF, ROOT/"psx3", ROOT/"tests"/"v3", OUT)
LOCAL = ("audit", "plans", "stage", "inputs", "journal", "field", "datasets", "models")


def fingerprint(path):
    resolved = path.resolve(strict=True)
    require(not path.is_symlink() and resolved.is_relative_to(ROOT.resolve())
            and path.is_file(), "Untrusted evidence path")
    return sha_path(path)


def digest_set(portable):
    items = {}
    for root in ROOTS if portable else ROOTS+tuple(STORE/k for k in LOCAL):
        require(root.is_dir() and not root.is_symlink(), "Missing study path")
        for p in sorted(root.rglob("*")):
            if not p.is_file() or p in (INDEX, SEAL) or "__pycache__" in p.parts:
                continue
            key = p.relative_to(ROOT).as_posix()
            require(p.suffix not in {".part", ".pyc"} and key not in items and "private" not in p.parts
                    and not p.name.startswith("tmp"), "Unrecognized artifact "+key)
            items[key] = fingerprint(p)
    # Leading CRLF conversion is not a different report on Windows Git checkouts.
    items[REPORT.name] = sha(REPORT.read_bytes().replace(b"\r\n", b"\n"))
    return items


def signatures():
    n = 0
    for path in OUT.rglob("*.json"):
        if path == SEAL:
            continue
        record = read(path)
        if "signature" in record:
            signed(path)
            n += 1
    return n


def catalog(portable=False, create=False):
    require(not (portable and create), "Full evidence required for the initial seal")
    previous("portable" if portable else "check")
    observed = check(local=not portable)
    info = digest_set(portable)
    if create:
        require(not SEAL.exists() and not INDEX.exists(), "Sealed already")
        content = "".join(f"{v}  {k}\n" for k, v in sorted(info.items())).encode()
        atomic(INDEX, content)
        private = sum(k.startswith("v3_artifacts/") for k in info)
        save(SEAL, {"catalog": sha(content), "files": len(info), "public": len(info)-private,
                    "local": private, "stage": 3, "independent": False, "phase4": False,
                    "evidence": observed, "signatures": signatures(),
                    "model_registry": sha_path(OUT/"models.json"),
                    "input_registry": sha_path(OUT/"holdout.json"),
                    "historical": sha_path(ROOT/"reports"/"v25"/"checksum_receipt.json")})
    obj = signed(SEAL)
    require(sha_path(INDEX) == obj["catalog"] and obj["evidence"] == observed
            and obj["model_registry"] == sha_path(OUT/"models.json")
            and obj["input_registry"] == sha_path(OUT/"holdout.json")
            and obj["historical"] == sha_path(ROOT/"reports"/"v25"/"checksum_receipt.json")
            and obj["stage"] == 3 and not obj["phase4"] and not obj["independent"]
            and signatures() == obj["signatures"], "Seal or evidence mismatch")
    records = INDEX.read_text("utf8").splitlines()
    expected = {p: d for d, p in (record.split("  ", 1) for record in records)}
    require(len(records) == len(expected) == obj["files"], "Catalog length")
    if portable:
        expected = {p: v for p, v in expected.items() if not p.startswith("v3_artifacts/")}
    delta = sorted(k for k in set(expected) | set(info) if expected.get(k) != info.get(k))
    require(not delta, "Changed files "+str(delta[:4]))
    require(len(info) == obj["public" if portable else "files"], "Coverage")
    print("Phase 3", "portable" if portable else "full", "verified", len(info), "files",
          obj["signatures"], "public signatures", "catalog", obj["catalog"],
          "receipt", sha_path(SEAL), flush=True)
    return obj


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("create", "check", "portable"))
    action = parser.parse_args().mode
    catalog(portable=action=="portable", create=action=="create")
