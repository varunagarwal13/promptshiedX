"""Public manifest download. Validate each file before installing it in the local model store."""
import hashlib
import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from psxv2.artifacts import atomic, sha_path, write
from .common import MANIFEST, MODEL, OUT, WORK

REPO, TAG = MODEL.split(":")
REGISTRY = f"https://registry.ollama.ai/v2/library/{REPO}"
CACHE = WORK/"ollama"
PARTS = WORK/"download"
PIECE = 16 * 1024**2


def request(url, headers=None):
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity", **(headers or {})})
    result = urllib.request.urlopen(req, timeout=55)
    if not result.url.startswith("https://"):
        result.close()
        raise ValueError("Expected HTTPS artifact transport")
    return result


def fetch_piece(url, start, size, part, total):
    if part.is_file() and part.stat().st_size == size:
        return part
    for trial in range(6):
        try:
            with request(url, {"Range": f"bytes={start}-{start+size-1}"}) as res:
                if res.status != 206 or res.headers.get("Content-Range") != (
                    f"bytes {start}-{start+size-1}/{total}"
                ):
                    raise OSError("Server returned a different byte range")
                data = res.read(size + 1)
                if len(data) != size:
                    raise OSError("Range length mismatch")
            atomic(part,data)
            return part
        except OSError:
            if trial == 5:
                raise
            time.sleep(1 + trial)


def fetch_blob(record):
    kind, digest = record["digest"].split(":")
    if kind!="sha256" or len(bytes.fromhex(digest))!=32:
        raise ValueError("Missing publisher digest")
    size=record["size"]
    dest=CACHE/"blobs"/("sha256-"+digest)
    if not dest.exists():
        url=REGISTRY+"/blobs/"+record["digest"]
        if size < PIECE:
            with request(url) as res:
                data=res.read(size+1)
            if len(data)!=size or hashlib.sha256(data).hexdigest()!=digest:
                raise OSError("Blob digest mismatch")
            atomic(dest,data)
        else:
            folder=PARTS/digest
            folder.mkdir(parents=True,exist_ok=True)
            dest.parent.mkdir(parents=True,exist_ok=True)
            partial=folder/"assembled"
            starts=range(0,size,PIECE)
            with ThreadPoolExecutor(max_workers=5) as pool,partial.open("wb") as out:
                jobs=pool.map(lambda start:fetch_piece(url,start,min(PIECE,size-start),
                    folder/f"{start:012}.part",size), starts)
                for i,part in enumerate(jobs,1):
                    out.write(part.read_bytes())
                    if i%10==0: print("Verified transport ranges",i,"/",len(starts),flush=True)
            if partial.stat().st_size!=size or sha_path(partial)!=digest:
                raise OSError("Assembled model digest mismatch")
            os.replace(partial,dest)
    if dest.stat().st_size!=size or sha_path(dest)!=digest:
        raise ValueError("Cached model digest changed")


def download():
    with request(REGISTRY+"/manifests/"+TAG) as res:
        data=res.read(100000)
    if hashlib.sha256(data).hexdigest()!=MANIFEST:
        raise ValueError("Publisher manifest changed")
    manifest=json.loads(data)
    for record in [manifest["config"],*manifest["layers"]]:
        fetch_blob(record)
    atomic(CACHE/"manifests"/"registry.ollama.ai"/"library"/REPO/TAG,data)
    write(OUT/"model_receipt.json",{"model":MODEL,"manifest_sha256":MANIFEST,
           "registry":REGISTRY,"layers":[manifest["config"],*manifest["layers"]]})
    print("Verified quantized model manifest and every blob")


if __name__=="__main__":
    download()
