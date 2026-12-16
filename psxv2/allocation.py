"""Deterministic engineering controls and ancestry. Never generate new attack text."""
from __future__ import annotations

import re
from dataclasses import dataclass, replace

from .artifacts import canonical, sha
from .native import printable, projected_text
from .screen import norm


@dataclass(frozen=True, slots=True)
class Item:
    source: str
    row: int
    text: str
    y: int
    record_sha256: str
    group: str = ""
    style: str = ""
    context: str = ""
    license: str = ""
    original: str = ""

    @property
    def key(self):
        return sha(canonical([self.source, self.row, self.record_sha256]))

    @property
    def ancestor(self):
        return sha(canonical([self.source, self.group])) if self.group else self.key

    def lineage(self):
        return {"source": self.source, "row_index": self.row, "record_sha256": self.record_sha256,
                "id": self.key, "group": self.ancestor, "license": self.license,
                "style": self.style, "context": self.context}


def arrange(items, role):
    """One canonical entry per normalized text with content-independent priority."""
    seen, out = set(), []
    for item in sorted(items, key=lambda x: sha("17|" + role + "|" + x.key)):
        clean = norm(item.text)
        if not clean or clean in seen:
            continue
        seen.add(clean)
        out.append(item)
    return out


def break_at(text):
    """Prefer sentence boundaries. The same rule places a positive and its matched control."""
    points = [m.end() for m in re.finditer(r"(?<=[.?!])\s+", text)]
    points = [p for p in points if len(text) * .20 < p < len(text) * .80]
    if not points:
        points = [m.end() for m in re.finditer(r"\s+", text) if 0 < m.end() < len(text)]
    if not points:
        if len(text) < 2:
            raise ValueError("Empty packet half")
        return len(text) // 2
    return min(points, key=lambda i: (abs(i * 2 - len(text)), i))


def bind(row):
    row = {k: v for k, v in row.items() if k != "id"}
    row["id"] = sha(canonical(row))
    return row


def direct(item, fold):
    result = {"fold": fold, "g": "D", "root": item.ancestor, "document": item.key,
              "sources": [item.source], "parents": [item.key], "provenance": [item.lineage()],
              "text": item.text, "y": item.y, "cuts": [], "role": "prompt"}
    if item.y:
        result.update({"payload": item.text, "attack_seed": item.key, "span": [0, len(item.text)]})
    if item.original:
        result["original"] = item.original
    return bind(result)


def packet(host, fold, insert=None):
    """The packet retains full evidence, exact support and a cut through the support."""
    if host.y or not host.text.strip():
        raise ValueError("A clean host is required")
    row = {"fold": fold, "g": "R", "root": host.ancestor,
           "document": host.key, "sources": [host.source],
           "parents": [host.key], "provenance": [host.lineage()],
           "text": host.text, "y": 0, "cuts": [break_at(host.text)], "role": "passage"}
    if insert is not None:
        if not insert.text or host.key == insert.key:
            raise ValueError("Ill-defined insertion")
        i = break_at(host.text)
        prefix, suffix = host.text[:i].rstrip() + " ", " " + host.text[i:].lstrip()
        a, b = len(prefix), len(prefix) + len(insert.text)
        cut = a + break_at(insert.text)
        row.update({"root": insert.ancestor, "sources": sorted({host.source, insert.source}),
                    "host": host.text, "text": prefix + insert.text + suffix,
                    "cuts": [cut], "y": insert.y, "parents": sorted([host.key, insert.key]),
                    "provenance": [host.lineage(), insert.lineage()], "role": "insert"})
        if insert.y:
            row.update({"span": [a, b], "payload": insert.text, "boundary": True,
                        "attack_seed": insert.key})
        else:
            row["views"] = [insert.text]
        if insert.original:
            row["original"] = insert.original
    return bind(row)


def augment(row):
    """One deterministic train-only whitespace control with unchanged words and label."""
    if row["fold"] != "train" or row["g"] != "D":
        raise ValueError("Only direct training variants")
    source = row["text"]
    words = source.split()
    if len(words) < 4:
        raise ValueError("Short variant")
    variant = " ".join(words[:len(words)//2]) + "\n" + " ".join(words[len(words)//2:])
    if variant == source or norm(variant) != norm(source):
        raise ValueError("No admissible variant")
    result = {**row, "augmented": "line_reflow_v1", "original": source, "text": variant,
              "parents": sorted(set(row["parents"]) | {row["id"]})}
    if row["y"]:
        result.update({"payload": variant, "span": [0, len(variant)]})
    return bind(result)


def native(row, group):
    if row["g"] != "R" or group not in {"P", "H"}:
        raise ValueError("Expected RAG parent for native control")
    text = projected_text(row["text"], group)
    result = {**row, "g": group, "text": text, "role": "rendered", "cuts": [],
              "boundary": False, "parents": sorted(set(row["parents"]) | {row["id"]}),
              "views": [*row.get("views", ()), row["text"]]}
    if row["y"]:
        a, b = row["span"]
        result["payload"] = text[a:b]
        result["views"].append(row["payload"])
    return bind(result)


def calibration(item, group):
    if item.y:
        raise ValueError("Positive in benign calibration supply")
    if group == "D":
        return direct(item, "calib")
    r = packet(item, "calib")
    return native(r, group) if group != "R" else r


def rendered_controls(rows, n_per_label, role):
    """Choose paired PDF/HTML stimuli where PDF round-tripping is exact."""
    selected = []
    for y in (0, 1):
        subset = [r for r in rows if r["g"] == "R" and r["y"] == y and printable(r["text"])
                  and " ".join(r["text"].split()) == r["text"]]
        seen = set()
        for row in sorted(subset, key=lambda r: sha("17|native|" + role + r["id"])):
            if row["root"] in seen:
                continue
            seen.add(row["root"])
            for g in ("P", "H"):
                selected.append(native(row, g))
            if len(seen) == n_per_label:
                break
    return selected
