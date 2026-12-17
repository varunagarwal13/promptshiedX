"""Range-based download recovery for the three large pinned LFS files."""
from concurrent.futures import ThreadPoolExecutor
import http.client
import json
import os
from pathlib import Path
import shutil
import time
import urllib.request

from psxv2.artifacts import read, sha_path, atomic
from .fetch import CONF, STORE, USER, remote, require

SIZE = 8 * 1024**2


def recover(kind, alias, name):
    repo, rev, selected = read(CONF / (kind+".json"))[alias]
    require(name in selected, "Unpinned path")
    with remote(f"https://huggingface.co/api/{kind}/{repo}/revision/{rev}?blobs=true") as res:
        meta = json.load(res)
    require(meta["sha"] == rev and not meta["gated"], "Version or access mismatch")
    item, = (i for i in meta["siblings"] if i["rfilename"] == name)
    n, digest = item["size"], item["lfs"]["sha256"]
    target = STORE / kind / alias / Path(name).name
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        require(sha_path(target) == digest, "Unexpected cache entry")
        return
    prefix = "datasets/" if kind == "datasets" else ""
    url = f"https://huggingface.co/{prefix}{repo}/resolve/{rev}/{name}"
    parts = STORE / "transfer" / digest
    parts.mkdir(parents=True, exist_ok=True)

    def retrieve(offset):
        last = min(offset+SIZE, n) - 1
        dest = parts / f"{offset}.slice"
        if dest.is_file() and dest.stat().st_size == last+1-offset:
            return dest
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity", "User-Agent": USER,
                                                   "Range": f"bytes={offset}-{last}"})
        for trial in range(6):
            try:
                with urllib.request.urlopen(req, timeout=50) as r:
                    require(r.url.startswith("https://") and r.status == 206 and
                            r.headers.get("Content-Range") == f"bytes {offset}-{last}/{n}",
                            "Requested range not available")
                    b = r.read(SIZE+1)
                    if len(b) != last+1-offset:
                        raise OSError("Incomplete range")
                atomic(dest, b)
                return dest
            except (OSError, TimeoutError, http.client.IncompleteRead) as e:
                print(alias, "retry", offset, type(e).__name__, getattr(e, "code", ""), flush=True)
                if trial == 5:
                    raise
                time.sleep(2**trial)
    temp = parts / "assembled"
    with ThreadPoolExecutor(max_workers=3) as pool, temp.open("wb") as out:
        for i, file in enumerate(pool.map(retrieve, range(0, n, SIZE))):
            with file.open("rb") as part:
                shutil.copyfileobj(part, out)
            if i % 8 == 0:
                print(alias, out.tell(), "/", n, flush=True)
    require(temp.stat().st_size == n and sha_path(temp) == digest, "LFS digest mismatch")
    if not target.exists():
        os.rename(temp, target)
    require(sha_path(target) == digest, "Wrong artifact")
    print(alias, digest, flush=True)


if __name__ == "__main__":
    recover("datasets", "wiki", "20231101.en/train-00000-of-00041.parquet")
    for alias in ("deepset", "piguard"):
        recover("models", alias, "model.safetensors")
