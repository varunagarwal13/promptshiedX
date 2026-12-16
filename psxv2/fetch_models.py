"""Fetch only the listed public files at locked model revisions. Never run Hub code."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import time
import urllib.request
from pathlib import Path

from .artifacts import CONFIGS, LOCAL, REPORTS, manifest, read, sha_path, write


def download(url: str, path: Path, digest: str | None) -> None:
    if path.is_file() and digest and sha_path(path) == digest:
        return
    temp = path.with_name(path.name + ".part")
    for retry in range(4):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "PromptShieldX-research/2"})
            with urllib.request.urlopen(request, timeout=180) as response:
                if response.status != 200 or not response.url.startswith("https://"):
                    raise ValueError("Invalid transfer")
                with temp.open("wb") as out:
                    shutil.copyfileobj(response, out, 1024 * 1024)
                expected = int(response.headers.get("Content-Length", "-1"))
                if expected >= 0 and temp.stat().st_size != expected:
                    raise IOError("Truncated transfer")
            if digest and sha_path(temp) != digest:
                raise ValueError("Weight checksum mismatch")
            if path.suffix == ".json":
                read(temp)
            os.replace(temp, path)
            return
        except (TimeoutError, OSError) as exc:
            print(path.name, type(exc).__name__, getattr(exc, "code", ""), flush=True)
            if retry == 3:
                raise RuntimeError(f"Download failed for {path.name}") from None
            time.sleep(2 ** retry)


def main() -> None:
    models = read(CONFIGS / "models.json")
    cli = argparse.ArgumentParser()
    cli.add_argument("aliases", nargs="+", choices=sorted(models))
    for alias in cli.parse_args().aliases:
        model = models[alias]
        loc = LOCAL / "models" / alias
        loc.mkdir(parents=True, exist_ok=True)
        repo, revision = model["repo"], model["revision"]
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not re.fullmatch("[a-f0-9]{40}", revision):
            raise ValueError("Invalid model reference")
        for item in model["files"]:
            if item not in {"config.json", "tokenizer_config.json", "tokenizer.json",
                            "special_tokens_map.json", "added_tokens.json", "vocab.txt",
                            "model.safetensors", "pytorch_model.bin", "spm.model"}:
                raise ValueError("Unexpected file")
            print(alias, item, flush=True)
            digest = model["weights_sha256"] if item.endswith((".bin", ".safetensors")) else None
            if item == "spm.model":
                digest = "c679fbf93643d19aab7ee10c0b99e460bdbc02fedf34b92b05af343b4af586fd"
            download(f"https://huggingface.co/{repo}/resolve/{revision}/{item}", loc / item, digest)
        write(REPORTS / "models" / f"{alias}.json",
              {"repo": repo, "revision": revision, "sha256": manifest(loc)})
        print(alias, "verified", flush=True)


if __name__ == "__main__":
    main()
