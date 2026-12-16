"""Final checksum inventory. Deliberately excludes the signing secret and legacy tree."""
from __future__ import annotations

import argparse

from .artifacts import CONFIGS, LOCAL, REPORTS, ROOT, atomic, read, sha, sha_path, write
from .protocol import sign_local, verify_local

INDEX = REPORTS / "SHA256SUMS"
SEAL = REPORTS / "checksum_receipt.json"
EXPLICIT = (ROOT / "ARCHITECTURE_CHANGELOG.md", ROOT / "app" / "core" / "gateway_v2.py")
BASES = (ROOT / "psxv2", ROOT / "tests" / "v2", CONFIGS, REPORTS, LOCAL)


def inventory():
    files = list(EXPLICIT)
    for base in BASES:
        if not base.is_dir() or base.is_symlink():
            raise FileNotFoundError("Missing or redirected evidence directory")
        for p in base.rglob("*"):
            if p in (INDEX, SEAL) or (LOCAL / "private") in p.parents:
                continue
            if p.is_symlink() or not p.resolve().is_relative_to(base.resolve()):
                raise ValueError("Evidence path redirected")
            if not p.is_file() or "__pycache__" in p.parts or p.suffix == ".pyc":
                continue
            if p.suffix == ".part":
                raise ValueError("Incomplete transfer")
            files.append(p)
    hashes = {}
    for path in files:
        name = path.relative_to(ROOT).as_posix()
        if name in hashes or "\n" in name or "\r" in name:
            raise ValueError("Invalid or duplicate path")
        hashes[name] = sha_path(path)
    return hashes


def create(check=False):
    entries = inventory()
    data = "".join(f"{digest}  {name}\n" for name, digest in sorted(entries.items())).encode()
    expected = {"catalog_sha256": sha(data), "files": len(entries),
                "local_artifacts": sum(name.startswith("v2_artifacts/") for name in entries),
                "scope": "Phase 2 workspace only, excluding secret key, catalog and its receipt",
                "includes_heldout": False, "release": False}
    if check:
        if INDEX.read_bytes() != data or verify_local(read(SEAL)) != expected:
            raise ValueError("Checksum verification failed")
        if read(SEAL)["public_key"] != read(REPORTS / "splits" / "train.json")["public_key"]:
            raise ValueError("Mismatched inventory issuer")
    else:
        atomic(INDEX, data)
        write(SEAL, sign_local(expected))
    print("verified" if check else "sealed", expected, "receipt_sha256", sha_path(SEAL))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    create(check=cli.parse_args().check)
