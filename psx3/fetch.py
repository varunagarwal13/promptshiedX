"""Fetch versioned public inputs as inert bytes. No upload or model execution."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from psxv2.artifacts import ROOT, read, sha_path, write

STORE = ROOT / "v3_artifacts"
CONF = ROOT / "configs" / "v3"
OUT = ROOT / "results" / "v3"
META_ID = "meta-llama/Llama-Prompt-Guard-2-86M"
META_PIN = "a8ded8e697ce7c355e395a0df51f94adb4a2fd27"
USER = "PromptShieldX-Evaluation/3.0 (offline security research)"


def require(test, msg):
    if not test:
        raise ValueError(msg)


def remote(url, timeout=120):
    require(url.startswith("https://"), "HTTPS required")
    req = urllib.request.Request(url, headers={"User-Agent": USER, "Accept-Encoding": "identity"})
    response = urllib.request.urlopen(req, timeout=timeout)
    require(response.status == 200 and response.url.startswith("https://"), "Unexpected response")
    return response


def get(url, dest, *, size=None, digest=None, blob=None, cap=1_100_000_000, allowed=STORE):
    """Pin both LFS bytes and regular Git blobs. Resume at file granularity."""
    require(dest.resolve().is_relative_to(allowed.resolve()) and not dest.is_symlink(),
            "Unsafe output path")
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix+".part")
    require(not part.is_symlink(), "Unsafe temporary path")

    def validate(path):
        n = path.stat().st_size
        require(0 < n <= cap and size in (None, n), "Wrong size " + dest.name)
        sha = sha_path(path)
        require(digest in (None, sha), "Digest mismatch " + dest.name)
        if blob and not digest:
            h = hashlib.sha1(f"blob {n}\0".encode())
            with path.open("rb") as f:
                while chunk := f.read(1 << 20):
                    h.update(chunk)
            require(h.hexdigest() == blob, "Git object mismatch " + dest.name)
        return {"url": url, "sha256": sha, "bytes": n, "lfs": digest, "git_blob": blob}

    if dest.exists():
        return validate(dest)
    for i in range(4):
        try:
            with remote(url) as r, part.open("wb") as f:
                while chunk := r.read(1 << 20):
                    require(f.tell()+len(chunk) <= cap, "Over byte limit")
                    f.write(chunk)
                require(int(r.headers.get("content-length", f.tell())) == f.tell(), "Short transfer")
            info = validate(part)
            os.replace(part, dest)
            return info
        except (OSError, TimeoutError) as exc:
            print("download", dest.name, type(exc).__name__, getattr(exc, "code", ""), flush=True)
            if i == 3 or getattr(exc, "code", 0) in (401, 403, 404):
                raise
            time.sleep(2**i)


def model_access():
    url = f"https://huggingface.co/{META_ID}/resolve/{META_PIN}/config.json"
    with remote(f"https://huggingface.co/api/models/{META_ID}/revision/{META_PIN}") as stream:
        status = json.load(stream)
    try:
        with remote(url) as stream:
            code, err = stream.status, None
    except urllib.error.HTTPError as exc:
        code, err = exc.code, exc.headers.get("x-error-code")
    require(status["sha"] == META_PIN, "Access check revision")
    return {"repo": META_ID, "revision": META_PIN, "config_url": url,
            "http": code, "error": err, "gated": status.get("gated"), "authenticated": False}


def hub(kind):
    require(kind in ("models", "datasets"), "Not a permitted catalog")
    root = STORE / kind
    dest = OUT / (kind + ".json")
    prefix = "" if kind == "models" else "datasets/"
    inputs = read(CONF / dest.name)
    results = {}
    for alias, (repo, revision, selection) in inputs.items():
        require(re.fullmatch(r"[a-z][a-z0-9_]+", alias)
                and re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", repo)
                and re.fullmatch(r"[0-9a-f]{40}", revision), "Invalid source identifier")
        api = f"https://huggingface.co/api/{kind}/{repo}/revision/{revision}?blobs=true"
        with remote(api) as r:
            body = json.load(r)
        require(body["sha"] == revision and not body.get("gated"), "Unavailable revision")
        index = {row["rfilename"]: row for row in body["siblings"]}
        info = {}
        for name in selection:
            require(name in index and re.fullmatch(r"[\w./-]+", name) and ".." not in name,
                    "Unknown file " + name)
            item = index[name]
            url = f"https://huggingface.co/{prefix}{repo}/resolve/{revision}/{name}"
            loc = root / alias / Path(name).name
            # Any upstream implementation is stored only for comparison as a text reference.
            if name.endswith(".py"):
                loc = loc.with_suffix(".py.txt")
            meta = get(url, loc, size=item["size"], digest=item.get("lfs", {}).get("sha256"),
                       blob=item["blobId"])
            print(alias, name, meta["bytes"], meta["sha256"][:12], flush=True)
            info[loc.name] = meta
        results[alias] = {"repo": repo, "revision": revision, "files": info,
                          "license_card": (body.get("cardData") or {}).get("license"),
                          "created": body.get("createdAt")}
    payload = {"sources": results, "plan": sha_path(CONF/dest.name)}
    if kind == "models":
        payload["meta_status"] = model_access()
    if dest.exists():
        require(read(dest) == payload, "Receipt drift")
    else:
        write(dest, payload)
    print(dest.name, sha_path(dest))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("catalog", choices=("models", "datasets"))
    hub(cli.parse_args().catalog)
