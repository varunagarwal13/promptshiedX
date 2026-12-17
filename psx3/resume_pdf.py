"""Recover only complete, digest-checked pre-score PDF records after a stopped renderer."""
from __future__ import annotations

from collections import Counter
import gzip
import json
import os
from pathlib import Path
import zlib

from psxv2.artifacts import sha, sha_path, write
from psx25.base import signed
from .fetch import OUT, STORE, require
from .stage import member, path, plan_path, verify, ROOT, public_origin
from .transport import checked_bytes, output, rows, encode, unpack


def partial(stream):
    while True:
        try:
            line = stream.readline()
            if not line or not line.endswith(b"\n"):
                break
            yield json.loads(line)
        except EOFError:
            break


def run():
    require(not (OUT/"start.json").exists() and not (OUT/"holdout.json").exists(),
            "Scoring or holdout already sealed")
    if path("P","json").exists():
        verify("P")
        return
    suffix = {b"x^": "ir", b"%P":"native", b"\x1f\x8b":"jsonl.gz"}
    folder = STORE / "interrupted_render"
    folder.mkdir(exist_ok=True)
    for loc in list(ROOT.glob("tmp*")):
        require(loc.is_file() and not loc.is_symlink() and loc.parent == ROOT, "Bad temp path")
        with loc.open("rb") as handle:
            target = folder / ("P."+suffix[handle.read(2)])
        require(not target.exists(), "Another interrupted file exists")
        os.rename(loc, target)
    schedule = plan_path("P")
    require(sha_path(schedule) == signed(OUT/"allocation.json")["panels"]["P"]["sha256"],
            "Original PDF plan changed")
    counts, old_count = Counter(), 0
    with (gzip.open(folder/"P.jsonl.gz") as log, (folder/"P.ir").open("rb") as ir,
          (folder/"P.native").open("rb") as native, output(path("P","native")) as out,
          output(path("P","ir")) as serial, output(path("P","jsonl.gz"), compressed=True) as ledger):
        ready = partial(log)
        for i, case in enumerate(rows(schedule), 1):
            existing = next(ready, None)
            if existing:
                require(existing["unit"] == case["unit"], "Different archived order")
                members = existing["members"]
                for item, (y, origin) in zip(members, case["payloads"], strict=True):
                    g = item["gold"]
                    require(g["y"] == y and g["origin"] == public_origin(origin)
                            and g["host_origin"] == public_origin(case["host"])
                            and g["layer"] == case["layer"] and g["unit"] == case["unit"]
                            and g["id"] == sha(case["unit"]+"|"+origin["id"]+"|"+str(y)),
                            "Plan mismatch")
                    require(out.tell() == item["raw"][0] and serial.tell() == item["input"][0],
                            "Archive offset mismatch")
                    raw = checked_bytes(native, item["raw"])
                    encoded = checked_bytes(ir, item["input"])
                    require(g["native_sha256"] == sha(raw), "Wrong native bytes")
                    obj = json.loads(zlib.decompress(encoded))
                    require(obj["id"] == g["id"], "IR identifier mismatch")
                    for key, value in obj["docs"].items():
                        if value:
                            doc = unpack(value)
                            require(doc.digest == g["consumer"][key] and doc.text in item["views"]
                                    and (key == "plain" or doc.original == sha(raw)), "IR mismatch")
                    out.write(raw)
                    serial.write(encoded)
                old_count += 1
            else:
                if i == old_count+1:
                    print("Verified", old_count, "complete units. Resume", i, flush=True)
                members = [member(part, case, None, None, out, serial) for part in case["payloads"]]
            ledger.write(encode({"unit": case["unit"], "members": members}))
            for r in members:
                counts["rows"] += 1
                counts["parser_failures"] += int(bool(r["gold"]["input_errors"]))
            counts["units"] += 1
            if i % (1000 if existing else 50) == 0:
                print(i, dict(counts), flush=True)
    require(counts["units"] == 6000 and counts["rows"] == 6840, "Incomplete PDF schedule")
    info = {"panel":"P", "plan":sha_path(schedule), "counts":dict(counts), "parser":{},
            "disposition":{}, "script":sha_path(Path(__file__).with_name("stage.py")),
            "renderer":sha_path(Path(__file__).with_name("render.py")),
            "artifacts":{k:sha_path(path("P", k)) for k in ("native","ir","jsonl.gz")}}
    write(path("P","json"), info)
    verify("P")
    write(OUT/"render_resume.json", {"plan":info["plan"],"completed_prefix":old_count,
          "generated_tail":counts["units"]-old_count, "model_requests":0,
          "audit":sha_path(Path(__file__)), "stage":sha_path(path("P","json"))})
    print("PDF fully verified", dict(counts), flush=True)


if __name__ == "__main__":
    run()
