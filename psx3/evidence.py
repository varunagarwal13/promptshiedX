"""Verify the publicly replayable signatures, stage IDs and journal ordering."""
from __future__ import annotations

import gzip
import io
from itertools import islice
import json
import math

from psxv2.artifacts import ROOT, canonical, sha, sha_path
from psxv2.protocol import verify_local
from psx25.base import KEY, signed
from .fetch import require, OUT
from .transport import rows, encode

PRED = OUT/"predictions"
FINISH, START, READY, HOLDOUT = (OUT/(k+".json") for k in ("predictions", "start", "ready", "holdout"))
STAGES = ("D", "R", "P", "H", "A", "FP", "FH")


def pretty(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2)+"\n").encode()


def signature(obj):
    require(obj["independent"] is False and obj["public_key"] == KEY, "Unrecognized signer")
    return verify_local(obj)


def packed_digest(items):
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", filename="", mtime=0, compresslevel=4) as stream:
        for row in items:
            stream.write(encode(row))
    return sha(buffer.getvalue())


def validate_case(panel, gold, row):
    require(row["id"] == gold["id"] and gold["panel"] == panel and type(gold["y"]) is int
            and gold["y"] in (0, 1) and set(gold["consumer"]) == set(row["views"]),
            "Input or outcome misalignment")
    key = "plain" if "plain" in row["views"] else "intact" if panel == "R" else "native"
    require(row["standard_digest"] == gold["consumer"][key], "Plain-text substitution")
    for name, view in row["views"].items():
        if "failure" in view:
            require(view.get("digest") == gold["consumer"][name], "Failure projection differs")
            continue
        require(view["digest"] == gold["consumer"][name]
                and all(math.isfinite(float.fromhex(x)) for x in view["scores"].values()),
                "Altered or invalid continuous scores")
        if name == "split":
            a, b = gold["support"]["split"][0]
            c, = view["cuts"]
            require(a < c < b and view["scores"]["boundary"] is not None
                    and view["opportunities"]["boundary"] > 0, "Incomplete boundary control")


def pairs(panel):
    expected = signed(OUT/"manifests"/(panel+".json"))
    path = OUT/"manifests"/(panel+".jsonl.gz")
    require(sha_path(path) == expected["sha256"], "Gold changed")
    for y, obs in zip(rows(path), rows(PRED/(panel+".jsonl.gz")), strict=True):
        validate_case(panel, y, obs)
        yield y, obs


def check(*, local=False):
    commit, ready, start, end = map(signed, (HOLDOUT, READY, START, FINISH))
    require(end["start"] == sha_path(START) and start["readiness"] == sha_path(READY)
            and ready["scored"] == 0 and end["scores_locked"] is True and end["tuning"] is False
            and end["phase4"] is False and commit["phase4"] is False and
            start["holdout"] == end["holdout"] == sha_path(HOLDOUT)
            and start["models"] == ready["models"] and start["no_fit"]
            and set(end["panels"]) == set(commit["panels"]) == set(STAGES)
            and set(ready["admission"]) == set(STAGES), "Incomplete evaluation")
    for name, digest in ready["lock"]["versions"].items():
        require(sha_path(ROOT/name) == digest, "Changed preregistered dependency "+name)
    proof = signed(OUT/"overlap.json")
    require(commit["proof"] == sha_path(OUT/"overlap.json") and
            sum(proof["development"].values()) == 84154 and not proof["source_intersections"]
            and not any(proof["intersections_after_filter"].values()), "Invalid overlap proof")
    journal = OUT/"journal.jsonl.gz"
    require(end["journal"]["sha256"] == sha_path(journal), "Journal changed")
    chain = sha_path(START)
    index = {obj["payload"]["request"]["name"]: obj for obj in rows(journal)}
    require(len(index) == end["journal"]["count"], "Repeated shard")
    n = shards = 0
    retained = set()
    seconds = {}
    failures = {}
    for p in STAGES:
        panel_info = signed(OUT/"manifests"/(p+".json"))
        require(commit["panels"][p] == sha_path(OUT/"manifests"/(p+".json"))
                and end["panels"][p]["sha256"] == sha_path(PRED/(p+".jsonl.gz"))
                and end["panels"][p]["count"] == panel_info["count"], "Changed results")
        it = pairs(p)
        count, seconds[p], failures[p] = 0, 0., 0
        previous = ""
        for j, check_key in enumerate(ready["admission"][p]["checks"]):
            name = f"{p}-{j:04}"
            part = index[name]
            item = signature(part)
            block = list(islice(it, item["count"]))
            ids = [r["id"] for _, r in block]
            for y, r in block:
                require(y["id"] > previous, "Duplicate order")
                previous = y["id"]
                retained.add(y["unit"])
                failures[p] += sum("failure" in v for v in r["views"].values())
            require(len(block) == item["count"] and item["request"]["previous"] == chain
                    and item["request"]["shape"] == check_key and
                    item["request"]["keys"] == sha(canonical(ids)) and
                    packed_digest(r for _, r in block) == item["sha256"], "Broken journal "+name)
            chain = sha(pretty(part))
            count += len(ids)
            shards += 1
            seconds[p] += item["seconds"]
        require(next(it, None) is None and count == panel_info["count"]
                and failures[p] == ready["admission"][p]["counts"]["unavailable"], "Wrong denominator")
        n += count
    require(chain == end["end"] and n == commit["rows"] and shards == len(index)
            and proof["accepted_sha256"] == sha(canonical(sorted(retained))), "Changed terminal state")
    if local:
        from .seal import verify_holdout
        verify_holdout()
    return {"ledger": sha_path(FINISH), "holdout": sha_path(HOLDOUT),
            "frozen": ready["lock"]["frozen"], "git_start": start["commit"],
            "rows": n, "shards": shards, "admission_failures": failures, "scoring_seconds": seconds}
