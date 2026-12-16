"""Acquire only preregistered public training archives after the hardware gate."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .artifacts import LOCAL, REPORTS, read, sha_path, write
from .fetch_models import download
from .protocol import preregistration, quarantine, require_pilot, sources


def source_file(alias, spec):
    return LOCAL / "raw" / alias / Path(spec["path"]).name


def validate_file(path, spec):
    if path.stat().st_size != spec["bytes"]:
        raise ValueError("Archive length mismatch")
    actual = sha_path(path)
    if spec["sha256"]:
        if actual != spec["sha256"]:
            raise ValueError("Archive checksum mismatch")
    else:
        # Small Hub Git objects have no LFS digest. Check the original Git
        # object ID and calculate SHA-256 independently on the resulting bytes.
        header = f"blob {spec['bytes']}\0".encode("ascii")
        if hashlib.sha1(header + path.read_bytes()).hexdigest() != spec["git_blob"]:
            raise ValueError("Archive Git object mismatch")
    return actual


def main():
    gate = require_pilot()
    pins = sources()
    source_receipt = {}
    write(REPORTS / "splits" / "held_out_test.json", quarantine())
    for key, pin in pins.items():
        path = source_file(key, pin)
        if not re.fullmatch(r"[0-9a-f]{40}", pin["revision"]):
            raise ValueError("Missing revision pin")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", pin["dataset"]):
            raise ValueError("Invalid upstream name")
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://huggingface.co/datasets/{pin['dataset']}/resolve/{pin['revision']}/{pin['path']}"
        if not path.exists():
            download(url, path, pin["sha256"])
        digest = validate_file(path, pin)
        source_receipt[key] = {**pin, "sha256": digest, "url": url}
        print("Verified", key, pin["split"], pin["bytes"], digest, flush=True)
    result = {"sources": source_receipt, "config_lock": preregistration(),
              "pilot_sha256": gate["receipt_sha256"]}
    print("Source receipt", write(REPORTS / "sources.json", result))


if __name__ == "__main__":
    main()
