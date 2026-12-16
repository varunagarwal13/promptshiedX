"""Final checksum inventory. Deliberately excludes the signing secret and legacy tree."""
from __future__ import annotations

import argparse
import re

from .artifacts import CONFIGS, LOCAL, REPORTS, ROOT, atomic, read, sha, sha_path, write
from .protocol import sign_local, verify_local

INDEX = REPORTS / "SHA256SUMS"
SEAL = REPORTS / "checksum_receipt.json"
EXPLICIT = (ROOT / "ARCHITECTURE_CHANGELOG.md", ROOT / "app" / "core" / "gateway_v2.py")
BASES = (ROOT / "psxv2", ROOT / "tests" / "v2", CONFIGS, REPORTS, LOCAL)


def inventory(*, portable=False):
    files = list(EXPLICIT)
    for base in BASES:
        if portable and base == LOCAL:
            continue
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
        if path.is_symlink() or not path.resolve().is_relative_to(ROOT.resolve()):
            raise ValueError("Redirected input")
        if name in hashes or "\n" in name or "\r" in name:
            raise ValueError("Invalid or duplicate path")
        hashes[name] = sha_path(path)
    return hashes


def public_subset(data):
    """Parse filenames as labels only. Never open any path supplied by an index."""
    portable, seen, private = {}, set(), 0
    for line in data.decode("utf8").splitlines():
        digest, sep, name = line.partition("  ")
        if (not sep or not re.fullmatch("[0-9a-f]{64}", digest) or name in seen
                or "\\" in name or ":" in name or any(s in {"", ".", ".."} for s in name.split("/"))
                or name.startswith("v2_artifacts/private/")):
            raise ValueError("Malformed inventory")
        seen.add(name)
        if name.startswith("v2_artifacts/"):
            private += 1
        else:
            portable[name] = digest
    if not portable or not private:
        raise ValueError("Incomplete inventory")
    return portable, private


def check_portable():
    """Verify a Git checkout without reading, copying or signing any local artifacts."""
    seal = read(SEAL)
    if seal["independent"] is not False:
        raise ValueError("Incorrect signer role")
    summary = verify_local(seal)
    data = INDEX.read_bytes()
    if (sha(data) != summary["catalog_sha256"] or summary["includes_heldout"] is not False
            or summary["release"] is not False):
        raise ValueError("Invalid checksum receipt")
    public, omitted = public_subset(data)
    if (public != inventory(portable=True) or summary["local_artifacts"] != omitted
            or summary["files"] != len(public) + omitted):
        raise ValueError("Changed portable evidence")
    signed = 0
    for file in REPORTS.rglob("*.json"):
        receipt = read(file)
        if "signature" in receipt:
            if receipt["independent"] is not False or receipt["public_key"] != seal["public_key"]:
                raise ValueError("Inconsistent issuer")
            verify_local(receipt)
            signed += 1
    for name in ("splits/train", "selection", "calibration", "validation", "integrity"):
        verify_local(read(REPORTS / (name + ".json")))
    print("portable verification", {"public_files": len(public), "verified_signatures": signed,
          "unchecked_local_files": omitted, "catalog_sha256": summary["catalog_sha256"],
          "public_key": seal["public_key"], "protected_comparison": "UNVERIFIED", "release": False})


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
    command = cli.add_mutually_exclusive_group()
    command.add_argument("--check", action="store_true")
    command.add_argument("--check-portable", action="store_true")
    args = cli.parse_args()
    if args.check_portable:
        check_portable()
    else:
        create(check=args.check)
