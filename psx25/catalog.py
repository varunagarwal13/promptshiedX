"""Portable and local checksum verification for both studies. No legacy datasets."""
from __future__ import annotations

import argparse
import re

from psxv2.artifacts import REPORTS, ROOT, atomic, read, sha, sha_path, write
from psxv2.catalog import INDEX as PREVIOUS_INDEX
from psxv2.catalog import SEAL as PREVIOUS_SEAL
from psxv2.catalog import inventory as previous_inventory
from psxv2.protocol import sign_local, verify_local

# Keep the verification path free of torch, scipy and tokenizer imports.
KEY = "041ed15a31046d331c3f40399c0e30276433527d76f6d2d3ace47f2ccdf7b4df"
PIN = "ad7f27d5b8e5fcdda24839df8ece4774414f5c211b55d4a9f7bd15c7e68eb9c0"
OUT = ROOT / "reports" / "v25"
STORE = ROOT / "v25_artifacts"
INDEX = OUT / "SHA256SUMS"
SEAL = OUT / "checksum_receipt.json"
ARCHIVE = OUT / "PHASE2_ARCHITECTURE_CHANGELOG.md"
HEADER = "ARCHITECTURE_CHANGELOG.md"
TREES = (ROOT / "psx25", ROOT / "tests" / "v25", ROOT / "configs" / "v25", OUT, STORE)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_public(obj):
    require(obj["public_key"] == KEY and obj["independent"] is False, "Unexpected local signer")
    return verify_local(obj)


def parse(data):
    result = {}
    for line in data.decode("utf8").splitlines():
        digest, sep, name = line.partition("  ")
        require(sep and re.fullmatch(r"[0-9a-f]{64}", digest) and name not in result
                and not any(ch in name for ch in ("\\", ":", "\n", "\r", "\x00"))
                and all(x not in ("", ".", "..", "private") for x in name.split("/")),
                "Invalid checksum entry")
        result[name] = digest
    require(result, "No checksums")
    return result


def file_hash(path):
    require(path.is_file() and not path.is_symlink()
            and path.resolve(strict=True) == ROOT.resolve(strict=True) / path.relative_to(ROOT),
            "Redirected or missing file")
    return sha_path(path)


def signatures(directory, exclude):
    n = 0
    for path in directory.rglob("*.json"):
        if path == exclude:
            continue
        item = read(path)
        if "signature" in item:
            verify_public(item)
            n += 1
    return n


def previous(portable):
    require(file_hash(PREVIOUS_INDEX) == PIN, "Original catalog changed")
    record = verify_public(read(PREVIOUS_SEAL))
    require(record["catalog_sha256"] == PIN and record["includes_heldout"] is False
            and record["release"] is False, "Prior scope changed")
    expected = parse(PREVIOUS_INDEX.read_bytes())
    public = {k: d for k, d in expected.items() if not k.startswith("v2_artifacts/")}
    n = len(expected)-len(public)
    require(record["files"] == len(expected) and record["local_artifacts"] == n, "Prior counts")
    actual = previous_inventory(portable=True)
    # The old seal commits to this path's bytes at fa3451c. Compare precisely
    # those bytes at their archived location, then verify the new root separately.
    actual[HEADER] = file_hash(ARCHIVE)
    require(actual == public, "Original portable evidence changed")
    if not portable:
        # Read only the study files committed by the hard-pinned old index.
        for name, digest in expected.items():
            if name.startswith("v2_artifacts/"):
                require(name.split("/")[1] in {"logs", "models", "parsed", "raw", "runs", "smoke", "splits"},
                        "Unknown local area")
                require(file_hash(ROOT / name) == digest, "Original local evidence changed")
    return {"catalog": PIN, "archived_changelog": actual[HEADER], "public": len(public),
            "local": n, "signed_reports": signatures(REPORTS, PREVIOUS_SEAL)}


def inventory(portable):
    output = {HEADER: file_hash(ROOT / HEADER)}
    for tree in TREES:
        if tree == STORE and portable:
            continue
        require(tree.is_dir() and not tree.is_symlink()
                and tree.resolve(strict=True) == ROOT.resolve(strict=True)/tree.relative_to(ROOT),
                "Missing or redirected study tree")
        for p in sorted(tree.rglob("*")):
            if p in (SEAL, INDEX) or "__pycache__" in p.parts or p.suffix == ".pyc":
                continue
            require(not p.is_symlink() and p.resolve(strict=True).is_relative_to(tree.resolve()),
                    "Unexpected link")
            if not p.is_file():
                continue
            name = p.relative_to(ROOT).as_posix()
            require(name not in output and "private" not in p.parts and p.suffix != ".part",
                    "Duplicate, private or incomplete artifact")
            output[name] = file_hash(p)
    return output


def payload(data, old):
    entries = parse(data)
    local = sum(k.startswith("v25_artifacts/") for k in entries)
    for name in ("validation.json", "validation_repeat.json", "leakage.json", "auxiliary.json",
                 "training_repeat.json", "thresholds_verified.json", "optimizer_verified.json",
                 "meta_repeat.json", "tail.json", "freeze.json"):
        verify_public(read(OUT / name))
    return {"prior": old, "catalog_sha256": sha(data), "files": len(entries),
            "local_artifacts": local, "public_files": len(entries)-local,
            "verified_signatures": signatures(OUT, SEAL), "includes_heldout": False,
            "scope": "Phase 2.5 code, inputs, engineering results and local evidence",
            "phase3_authorized": False, "release": False}


def run(action):
    portable = action == "portable"
    old = previous(portable)
    actual = inventory(portable)
    if action == "create":
        require(not INDEX.exists() and not SEAL.exists(), "Catalog already written")
        data = "".join(f"{d}  {name}\n" for name, d in sorted(actual.items())).encode("utf8")
        result = payload(data, old)
        require(result["local_artifacts"] and result["verified_signatures"], "Incomplete workspace")
        receipt = sign_local(result)
        verify_public(receipt)
        atomic(INDEX, data)
        write(SEAL, receipt)
    else:
        result = verify_public(read(SEAL))
        data = INDEX.read_bytes()
        require(result["catalog_sha256"] == sha(data), "Changed index")
        expected = parse(data)
        if portable:
            expected = {k: d for k, d in expected.items() if not k.startswith("v25_artifacts/")}
        require(expected == actual and result == payload(data, old), "Changed evidence set")
    omitted = old["local"]+result["local_artifacts"] if portable else 0
    print(action, result, "unchecked local files", omitted, "receipt", file_hash(SEAL))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    option = cli.add_mutually_exclusive_group(required=True)
    option.add_argument("--create", dest="action", action="store_const", const="create")
    option.add_argument("--check", dest="action", action="store_const", const="check")
    option.add_argument("--check-portable", dest="action", action="store_const", const="portable")
    run(cli.parse_args().action)
