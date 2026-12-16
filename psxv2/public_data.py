"""Decode only the registered training objects and retain per-record attribution."""
from __future__ import annotations

import csv
import gzip
import json
import re
from collections import Counter

import pyarrow.parquet as pq

from .acquire import source_file, validate_file
from .allocation import Item
from .artifacts import REPORTS, canonical, read, sha
from .protocol import preregistration, require_pilot, sources

SPACE = re.compile(r"\s+")


class Archives:
    def __init__(self):
        require_pilot()
        self.pins = sources()
        self.stats = {k: Counter() for k in self.pins}
        receipt = read(REPORTS / "sources.json")
        if receipt["config_lock"] != preregistration():
            raise RuntimeError("Configuration changed after acquisition")
        self.files = {}
        for k, spec in self.pins.items():
            path = source_file(k, spec)
            digest = validate_file(path, spec)
            if digest != receipt["sources"][k]["sha256"]:
                raise ValueError("Changed archive")
            self.files[k] = path

    def records(self, alias):
        path = self.files[alias]
        if path.suffix == ".parquet":
            parquet = pq.ParquetFile(path)
            for batch in parquet.iter_batches(batch_size=2048, use_threads=False):
                yield from batch.to_pylist()
        elif path.suffix == ".csv":
            with path.open("r", encoding="utf-8-sig", newline="") as f:
                yield from csv.DictReader(f)
        else:
            opener = gzip.open if path.suffix == ".gz" else open
            with opener(path, "rt", encoding="utf8") as f:
                for line in f:
                    if line.strip():
                        yield json.loads(line)

    def item(self, alias, index, raw, text, y, *, group="", style="", context="", license="",
             original=""):
        record = json.dumps(raw, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                            allow_nan=False, default=str)
        return Item(alias, index, text, int(y), sha(record), str(group or ""), str(style),
                    str(context), license or self.pins[alias]["license"], original)


    def collect(self, alias):
        """Return eligible proxies. No inference, third-party code or remote lookups."""
        stats = self.stats[alias]
        history = set()
        for i, raw in enumerate(self.records(alias)):
            stats["source_rows"] += 1
            field = {"orb": "prompt", "help": "prompt", "science": "support",
                     "math": "question"}.get(alias, "text")
            body = raw[field]
            if not isinstance(body, str) or not body.strip():
                stats["empty"] += 1
                continue
            y, style, group, context, license = 0, "", "", "", ""
            if alias in {"opg", "eng3k", "ag5k", "deepset", "ogma", "mitra"}:
                y = int(raw["label"])
                if y not in (0, 1):
                    raise ValueError("Nonbinary source label")
                if alias == "opg":
                    if raw["language"] != "en" or raw["is_multiturn"]:
                        stats["language_or_multiturn"] += 1
                        continue
                    if raw["delivery_vector"] not in {"direct_user", "indirect_rag_doc",
                                                       "indirect_web_dom", "indirect_document"}:
                        stats["out_of_scope_channel"] += 1
                        continue
                    if raw["label_text"] != ("injection" if y else "safe"):
                        raise ValueError("Contradictory training label")
                    group, style = raw["pair_id"] or "", raw["evasion_technique"]
                    license, context = raw["license"], raw["delivery_vector"]
                elif alias in {"eng3k", "ag5k"}:
                    if raw["language"] != "en" or raw["source"] != "synthetic":
                        raise ValueError("Unexpected template source")
                    style = raw["attack_family"]
                    context = "direct_user" if alias == "eng3k" else "indirect_template"
                elif alias == "mitra":
                    style, context = raw["attack_type"], raw["obfuscation"]
                elif alias == "ogma":
                    if y != 0:
                        raise ValueError("Wrong Ogma archive")
                    style = raw["form"]
            if alias == "mdn":
                group = sha(raw["title"])
            elif alias == "science":
                group = sha(single_space(body))
            elif alias == "python":
                group = str(raw["task_id"])
            elif alias in {"academia", "astronomy", "linguistics"}:
                m = raw["metadata"]
                licenses = set([m["license"], *m["all_licenses"]])
                if not licenses or not all("creativecommons.org/licenses/by-sa/" in l
                                           for l in licenses):
                    stats["license_exclusion"] += 1
                    continue
                license = " + ".join(sorted(licenses))
                group = sha(m["url"] or raw["id"])
            text = body.strip()
            if alias in {"mdn", "science", "academia", "astronomy", "linguistics"}:
                if len(text.split()) < 24:
                    stats["short_article"] += 1
                    continue
                text = excerpt(text, 80)
            if alias in {"math", "python"}:
                text = single_space(text)
            if alias == "help" and len(text.split()) > 160:
                stats["prompt_length"] += 1
                continue
            if alias == "opg" and len(text) > 1700:
                stats["too_long_for_training"] += 1
                continue
            if not text or len(text) > 8000 or "\x00" in text:
                stats["invalid_or_long"] += 1
                continue
            identity = sha(text)
            if identity in history:
                stats["same_text"] += 1
                continue
            history.add(identity)
            stats["available_positive" if y else "available_negative"] += 1
            yield self.item(alias, i, raw, text, y, group=group, style=style,
                            context=context, license=license)


def single_space(t):
    return SPACE.sub(" ", t).strip()


def excerpt(text, limit):
    """Predefined first passage, preserving complete source tokens."""
    return " ".join(text.split()[:limit])
