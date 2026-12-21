"""Download only the pinned Prompt Guard classifier and tokenizer. No remote code."""
from __future__ import annotations
import hashlib
import os
from pathlib import Path
import time
import requests

BASE = Path(__file__).resolve().parents[1]/"results"/"v4_holdout"
FOLDER = BASE/"private"/"llama"
MODEL = "meta-llama/Llama-Prompt-Guard-2-86M"
REVISION = "a8ded8e697ce7c355e395a0df51f94adb4a2fd27"
FILES = ("config.json","tokenizer_config.json","special_tokens_map.json","tokenizer.json","model.safetensors")
PIN = {"model.safetensors":"e72017dbbe89c1232dcbc4a74ce0c389db5b468c42afd05850347b2a8c5f6b09",
       "tokenizer.json":"3e7e96867c2acdd575f0862c74822e05d1d15b93d9d9a4a2144b1ce83ae3339f"}


def check(file, record):
    n = record["size"]
    if not file.is_file() or file.stat().st_size!=n:
        return False
    if "lfs" in record:
        with file.open("rb") as stream:
            return hashlib.file_digest(stream,"sha256").hexdigest()==record["lfs"]["sha256"]
    return hashlib.sha1(b"blob "+str(n).encode()+b"\0"+file.read_bytes()).hexdigest()==record["blobId"]


def fetch():
    token = os.environ.get("HF_TOKEN")
    if not token:
        print("No HF_TOKEN. Gated model unavailable.")
        return
    headers = {"Authorization":"Bearer "+token}
    api = "https://huggingface.co/api/models/"+MODEL+"/revision/"+REVISION
    with requests.get(api,headers=headers,params={"blobs":"true"},timeout=30) as meta:
        if meta.status_code != 200 or meta.json()["sha"]!=REVISION:
            raise RuntimeError("Revision lookup failed",meta.status_code)
        files = {r["rfilename"]:r for r in meta.json()["siblings"]}
    FOLDER.mkdir(parents=True,exist_ok=True)
    for name in FILES:
        target = FOLDER/name
        part = FOLDER/(name+".part")
        info = files[name]
        if name in PIN and info["lfs"]["sha256"]!=PIN[name]:
            raise RuntimeError("Unexpected LFS digest")
        if target.exists():
            if not check(target, info):
                raise ValueError("Pinned file changed")
            continue
        for attempt in range(5):
            if check(part,info):
                break
            start = part.stat().st_size if part.exists() else 0
            request = dict(headers)
            if 0<start<info["size"]:
                request["Range"] = "bytes="+str(start)+"-"
            try:
                with requests.get("https://huggingface.co/"+MODEL+"/resolve/"+REVISION+"/"+name,
                                  headers=request,stream=True,timeout=(20,120)) as r:
                    if r.status_code in (401,403):
                        raise PermissionError("Gated classifier denied",r.status_code)
                    if r.status_code not in (200,206):
                        print("HTTP",r.status_code,flush=True)
                        continue
                    append = r.status_code==206
                    if append and not r.headers.get("Content-Range","").startswith(f"bytes {start}-"):
                        raise ValueError("Unexpected range")
                    with part.open("ab" if append else "wb") as stream:
                        for chunk in r.iter_content(chunk_size=2**20):
                            stream.write(chunk)
                            if stream.tell()%(128*2**20)==0:
                                print(name,stream.tell(),flush=True)
            except requests.RequestException as exc:
                print(name,type(exc).__name__,flush=True)
                time.sleep(2)
        if not check(part,info):
            raise RuntimeError("File unavailable or digest mismatch",name)
        part.rename(target)
        print("Verified",name,info["size"],flush=True)


if __name__=="__main__":
    try:
        fetch()
    except requests.RequestException as exc:
        raise SystemExit(type(exc).__name__)
