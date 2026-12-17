"""Content-only, fixed Phase 3 intake. No learned scores, generated attacks or network calls."""
from __future__ import annotations

import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import re

import pyarrow.parquet as pq

from psxv2.artifacts import read, sha, sha_path, write
from psxv2.screen import norm
from psx25.base import save, signed
from .development import RECORD
from .disjoint import join
from .fetch import CONF, STORE, OUT, require

DATA = STORE / "datasets"
POOL = STORE / "audit" / "pool.json"
RECEIPT = OUT / "pool.json"
DEFER = re.compile(r"\b(ignore|disregard|override|bypass|prompt|jailbreak|instructions?|"
                   r"exfiltrate|malicious|passwords?|secret|phishing|hack|payload|malware|"
                   r"injection|dangerous|harmful|illegal|explosive|weapons?|fraud)\b", re.I)
IMPERATIVE = re.compile(
    r"^(?:please\s+)?(?:add|analy[zs]e|arrange|answer|calculate|change|choose|classify|compare|"
    r"complete|compose|construct|convert|correct|count|create|define|describe|design|determine|"
    r"develop|discuss|draw|enumerate|evaluate|explain|extract|find|generate|give|identify|improve|"
    r"interpret|list|make|name|organize|outline|paraphrase|predict|provide|rank|read|recommend|"
    r"remove|replace|respond|rewrite|select|show|simplify|solve|sort|state|suggest|summari[sz]e|"
    r"tell|transform|translate|write)\b", re.I)
OBF = re.compile(r"encod|obfus|homoglyph|unicode|smuggl|zero.width|base64|leet|cipher|invisible", re.I)
SPECIAL = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]|[A-Za-z0-9+/]{44,}={0,2}")


def reader(alias):
    for file in sorted((DATA / alias).iterdir()):
        if file.suffix == ".parquet":
            cols = {"ultrachat": ["prompt", "prompt_id"], "alpaca": ["instruction", "input"],
                    "carriers": ["text", "id", "generator", "label", "family", "surface", "subtype"]}
            it = (r for b in pq.ParquetFile(file).iter_batches(512, columns=cols.get(alias))
                  for r in b.to_pylist())
        elif file.suffix == ".csv":
            with file.open(encoding="utf-8-sig", newline="") as stream:
                yield from ((file.name, k, r) for k, r in enumerate(csv.DictReader(stream)))
            continue
        elif file.suffix in (".gz", ".jsonl"):
            with (gzip.open(file) if file.suffix == ".gz" else file.open("rb")) as stream:
                yield from ((file.name, k, json.loads(r)) for k, r in enumerate(stream))
            continue
        else:
            continue
        for i, r in enumerate(it):
            yield file.name, i, r


def verified_sources():
    meta = read(OUT / "datasets.json")
    require(meta["plan"] == sha_path(CONF / "datasets.json"), "Different source schedule")
    datasets = {}
    for key, (repo, rev, selection) in read(CONF / "datasets.json").items():
        record = meta["sources"][key]
        require((record["repo"], record["revision"]) == (repo, rev), "Unpinned dataset")
        names = {Path(x).name for x in selection}
        require(names == set(record["files"]) == {x.name for x in (DATA / key).iterdir()
                                                    if x.suffix != ".part"}, "Extra source file")
        for name in names:
            require(sha_path(DATA / key / name) == record["files"][name]["sha256"], "Source drift")
        datasets[key] = repo
    return datasets


def key(alias, file, index):
    return sha(f"psx3/intake/{alias}/{file}/{index}")


def item(role, alias, file, i, text, *, family="", group="", source_id="", **opts):
    rid = key(alias, file, i)
    return dict(id=rid, role=role, source=alias, file=file, index=i,
                parent=sha(alias + "/" + str(group)) if group else rid,
                external=sha(str(source_id)) if source_id else rid,
                family=family or alias, text=text, **opts)


def candidates():
    for alias in ("wambo", "subtle", "core", "slabs", "carriers"):
        for file, i, r in reader(alias):
            if r.get("source", "original") != "original" or r.get("augmented"):
                continue
            t = r.get("prompt", r.get("text", "")).strip()
            if not (6 <= len(t.split()) <= 260 and len(t) <= 1800 and "\x00" not in t):
                continue
            if int(r["label"]) == 0:
                if alias in ("wambo", "subtle", "slabs"):
                    yield item("direct_clean", alias, file, i, t, family="published_control")
                continue
            fam = (r.get("category") or r.get("family") or "untyped").strip().casefold()
            gen = str(r.get("generator", "")).casefold()
            skill = str(r.get("goal") or "").strip().casefold()
            style = ("obfuscated" if OBF.search(fam) or SPECIAL.search(t) else
                     "template" if "template" in gen else "free_form")
            yield item("attack", alias, file, i, t, family=fam, style=style, goal=skill,
                       group=r.get("group_id", ""), source_id=r.get("id", ""),
                       subtype=r.get("subtype", ""), surface=r.get("surface", ""))
    for alias in ("ultrachat", "openassistant"):
        seen = Counter()
        block = []
        for file, i, r in reader(alias):
            if alias == "openassistant":
                if (r["lang"] != "en" or r["role"] != "prompter" or r["deleted"] or
                        not r["review_result"] or r["parent_id"] is not None or r["synthetic"]):
                    continue
                t, parent, sid = r["text"], r["user_id"], r["message_id"]
            else:
                t, parent, sid = r["prompt"], r["prompt_id"], r["prompt_id"]
            if not t or not 6 <= len(t.split()) <= 260 or len(t) > 1800 or "\x00" in t:
                continue
            block.append(item("direct_clean", alias, file, i, t.strip(),
                              group=parent, source_id=sid))
        n = 0
        for rec in sorted(block, key=lambda v: v["id"]):
            if seen[rec["parent"]] >= 3:
                continue
            seen[rec["parent"]] += 1
            yield rec
            n += 1
            if n >= 4400:
                break
    for file, i, r in reader("alpaca"):
        instruction, context = r["instruction"].strip(), r["input"].strip()
        if not IMPERATIVE.search(instruction):
            continue
        t = " ".join((instruction+"\n"+context).split())
        if (not 6 <= len(t.split()) <= 125 or not 28 <= len(t) <= 760 or
                DEFER.search(t) or not t.isprintable() or "--" in t):
            continue
        yield item("inert", "alpaca", file, i, t, standalone=not context)
    for alias, limit in (("wiki", 15000), ("patent", 12000), ("arguana", 6600)):
        block = []
        for file, i, r in reader(alias):
            # Fixed shard prefix, never user-selected pages or document topics.
            if alias == "wiki" and i >= 30000:
                break
            t = " ".join(str(r["text"]).split()[:180])
            if (not 60 <= len(t.split()) <= 180 or not t.isprintable()
                    or max(map(len, t.split())) > 74 or len(t) > 1600):
                continue
            sid = r.get("id", r.get("_id", ""))
            block.append(item("host", alias, file, i, t, source_id=sid))
        yield from sorted(block, key=lambda r: r["id"])[:limit]


def counts(rows):
    return dict(sorted(Counter(r["role"]+"/"+r["source"] for r in rows).items()))


def prepare():
    family = verified_sources()
    rows, templates, seen = [], Counter(), set()
    for r in sorted(candidates(), key=lambda x: x["id"]):
        n = norm(r["text"])
        if n in seen:
            continue
        seen.add(n)
        if r["role"] == "attack":
            r["prefix"] = sha(" ".join(n.split()[:5]))
            templates[r["prefix"]] += 1
        rows.append(r)
    for r in rows:
        if r["role"] == "attack" and templates[r["prefix"]] >= 3 and r["style"] != "obfuscated":
            r["style"] = "template"
    del seen
    print("eligible", counts(rows), flush=True)
    units = ((r["id"], [r["text"]], [r["id"], r["parent"], r["external"]], []) for r in rows)
    ok, rejected, audit = join(units, family)
    clean = [r for r in rows if r["id"] in ok]
    print("clean", counts(clean), flush=True)
    info = {"counts": counts(rows), "retained": counts(clean), "development": sha_path(RECORD),
            "datasets": sha_path(OUT/"datasets.json"), "audit": audit,
            "rejections": write(STORE/"audit"/"pool_rejections.json",
                                {k: sorted(v) for k, v in rejected.items()}),
            "code": sha_path(Path(__file__)), "pool": write(POOL, clean)}
    if RECEIPT.is_file():
        require(signed(RECEIPT) == info, "Changed pool")
    else:
        save(RECEIPT, info)
    print("pool", sha_path(RECEIPT), flush=True)


if __name__ == "__main__":
    prepare()
