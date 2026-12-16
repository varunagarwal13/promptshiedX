"""Versioned canonical IR for text-only consumers.

The evidence log omits decoded content. Local callers retain the immutable
source bytes. No structured source can be rewritten in place by this module.
"""
from __future__ import annotations

import bisect
import re
import unicodedata
from dataclasses import asdict, dataclass, replace
from typing import Any

import regex

from .artifacts import canonical, sha
from .protocol import Group

MAX_BYTES = 10 * 1024 * 1024
MAX_CHUNKS = 64


def alias_view(text):
    """Compare normalized consumers without changing the authorized byte view."""
    cleaned = (ch for ch in unicodedata.normalize("NFKC", text)
               if unicodedata.category(ch) not in {"Cf", "Cs"})
    return " ".join("".join(cleaned).casefold().split())


@dataclass(frozen=True)
class Atom:
    aid: str
    start: int
    end: int
    byte_start: int
    byte_end: int
    digest: str
    native: dict[str, Any]
    visibility: str
    reasons: tuple[str, ...]
    reversible: bool
    consumer: bool
    equivalent: str


@dataclass(frozen=True)
class Document:
    group: str
    original: str
    text: str
    atoms: tuple[Atom, ...]
    cuts: tuple[int, ...]
    views: dict
    failures: tuple[str, ...] = ()
    policy_hash: str = ""
    task: str = ""

    @property
    def digest(self):
        return sha(self.text)

    def validate(self):
        Group(self.group)
        if self.failures or not self.text.strip():
            raise ValueError("Incomplete ingestion")
        if len(self.text.encode()) > MAX_BYTES:
            raise ValueError("Content too large")
        if (len(self.cuts) >= MAX_CHUNKS or tuple(sorted(set(self.cuts))) != self.cuts
                or any(c <= 0 or c >= len(self.text) for c in self.cuts)):
            raise ValueError("Invalid segmentation")
        prev = bytepos = 0
        ids = set()
        for atom in self.atoms:
            if atom.aid in ids:
                raise ValueError("Duplicate atom ID")
            ids.add(atom.aid)
            if not atom.consumer:
                if not (atom.start == atom.end == atom.byte_start == atom.byte_end == -1):
                    raise ValueError("Unconsumed range")
                continue
            if not (prev <= atom.start < atom.end <= len(self.text)):
                raise ValueError("Broken source binding")
            separator = self.text[prev:atom.start]
            if separator not in {"", "\n"}:
                raise ValueError("Unexpected unbound bytes")
            part = self.text[atom.start:atom.end]
            bytepos += len(separator)
            if (bytepos != atom.byte_start or sha(part) != atom.digest
                    or bytepos + len(part.encode()) != atom.byte_end):
                raise ValueError("Bad evidence mapping")
            prev = atom.end
            bytepos = atom.byte_end
        if prev != len(self.text):
            raise ValueError("Unmapped trailing text")

    def evidence(self):
        return {"schema": 1, "original_sha256": self.original, "consumer_sha256": self.digest,
                "policy_sha256": self.policy_hash, "task_sha256": sha(self.task),
                "group": self.group, "cuts": self.cuts, "views": self.views,
                "atoms": [asdict(a) for a in self.atoms], "failures": self.failures}

    def overlapping(self, intervals):
        return tuple(a for a in self.atoms if a.consumer and any(
            a.start < b and a.end > l for l, b in intervals))


class Builder:
    def __init__(self, group: str, raw: bytes):
        self.group = Group(group).value
        self.raw = sha(raw)
        self.atoms = []
        self.chunks = []
        self.length = self.byte_length = 0
        self.views, self.failures = {}, []
        if len(raw) > MAX_BYTES:
            raise ValueError("Raw input too large")

    def add(self, text: str, native: dict, *, visibility="visible", reasons=(),
            reversible=True, consume=True, separator="\n", equivalent=None):
        if not text:
            return
        if consume:
            prefix = separator if self.chunks else ""
            self.chunks.append(prefix + text)
            start = self.length + len(prefix)
            byte_start = self.byte_length + len(prefix.encode())
            self.length = end = start + len(text)
            self.byte_length = byte_end = byte_start + len(text.encode())
        else:
            start = end = byte_start = byte_end = -1
        digest = sha(text)
        aid = sha(canonical([self.raw, self.group, len(self.atoms), native, digest]))
        self.atoms.append(Atom(aid, start, end, byte_start, byte_end, digest, native,
                               visibility, tuple(sorted(set(reasons))),
                               bool(reversible and consume), consume,
                               equivalent or sha(alias_view(text))))

    def finish(self, cuts=()):
        return Document(self.group, self.raw, "".join(self.chunks), tuple(self.atoms),
                        tuple(cuts), self.views, tuple(self.failures))


def text_document(text: str, group="R", cuts=(), *, object_id=None):
    if group not in {"D", "R"}:
        raise ValueError("Native formats must use their parser")
    if group == "D" and cuts:
        raise ValueError("Direct prompts cannot supply retrieval cuts")
    b = Builder(group, text.encode())
    start = offset = 0
    # Keep exact separators and UTF-8 offsets. No lossy normalizer in the
    # consumer path. All security normalization is a separate evidence view.
    bounds = sorted(set(cuts).union(m.end() for m in re.finditer(r"[^\n]+\n*|\n+", text)))
    for end in bounds:
        if not start < end <= len(text):
            raise ValueError("Invalid text span")
        part = text[start:end]
        n = len(part.encode())
        b.add(part, {"type": "text", "object": object_id or b.raw,
                     "raw": [offset, offset + n], "rank": bisect.bisect_right(cuts, start)},
              separator="", reversible=group != "D")
        start, offset = end, offset + n
    b.views = {"text": b.raw, "joined": sha(text),
               "token_order": "consumed", "version": "literal-1"}
    doc = b.finish(cuts)
    doc.validate()
    return doc


def scoped_edit(doc: Document, aids: set[str], facts: tuple[str, ...]) -> tuple[Document, dict]:
    """Only edit derived text with full, exact mapping and a fact contract."""
    doc.validate()
    if doc.group == "D" or not facts or not aids or any(not f.strip() for f in facts):
        raise ValueError("No edit contract")
    chosen = [a for a in doc.atoms if a.aid in aids]
    if len(chosen) != len(aids) or any(not a.consumer or not a.reversible for a in chosen):
        raise ValueError("Unknown coordinates")
    aliases = {a.equivalent for a in chosen}
    closure = [a for a in doc.atoms if a.consumer and a.equivalent in aliases]
    if any(not a.reversible or not a.native for a in closure):
        raise ValueError("Ambiguous coordinates")
    if any(doc.text.count(f) != 1 for f in facts):
        raise ValueError("Ambiguous fact contract")
    for fact in facts:
        location = doc.text.index(fact)
        if any(a.start < location + len(fact) and location < a.end for a in closure):
            raise ValueError("Required fact was selected")
    replacement = "\n[removed]\n"
    content = doc.text
    cuts = list(doc.cuts)
    for a in reversed(closure):
        if any(a.start < c < a.end for c in cuts):
            raise ValueError("Crossing an unaligned consumer boundary")
        cuts = [c if c < a.end else c + len(replacement) - a.end + a.start for c in cuts]
        content = content[:a.start] + replacement + content[a.end:]
    if any(content.count(f) != 1 for f in facts):
        raise ValueError("Required fact was changed")
    normalized = alias_view(content)
    for a in closure:
        witness = alias_view(doc.text[a.start:a.end])
        if not witness or witness in normalized:
            raise ValueError("Residual or empty witness")
    # The raw intervals in the reparsed projection address the derived bytes.
    # The edit ledger links them to the immutable, original source.
    result = text_document(content, "R", cuts, object_id=sha(content))
    result = replace(result, group=doc.group, original=doc.original, task=doc.task,
                     policy_hash=doc.policy_hash, views={"derived_text": sha(content),
                     "source_view": doc.digest, "reparsed": True})
    result.validate()
    return result, {"before": doc.digest, "after": result.digest,
                    "alias_ids": [a.aid for a in closure],
                    "ranges": [[a.byte_start, a.byte_end] for a in closure],
                    "replacement_sha256": sha(replacement), "preserved": len(facts)}


def normalized_trace(text: str):
    """Diagnostic grapheme view. Input to scorers remains the original string."""
    spans, values = [], []
    bytepos = 0
    for match in regex.finditer(r"\X", text):
        raw = match.group(0)
        end = bytepos + len(raw.encode())
        out = unicodedata.normalize("NFKC", raw).casefold()
        for ch in out:
            values.append(ch)
            spans.append((match.start(), match.end(), bytepos, end))
        bytepos = end
    return "".join(values), tuple(spans)


def alignment_log(doc: Document):
    doc.validate()
    normalized, offsets = normalized_trace(doc.text)
    previous, last, aliases = 0, None, {}
    synthetic, edges = [], []
    for a in doc.atoms:
        if not a.consumer:
            continue
        if a.start > previous:
            synthetic.append([previous, a.start, "template_newline"])
        if last:
            edges.append([last, a.aid, "next_consumed"])
        if a.equivalent in aliases:
            edges.append([aliases[a.equivalent], a.aid, "same_evidence"])
        aliases[a.equivalent] = a.aid
        previous, last = a.end, a.aid
    return {"unicode": unicodedata.unidata_version, "view": "grapheme-NFKC-casefold",
            "normalized_sha256": sha(normalized), "normalized_to_scalars_bytes": offsets,
            "synthetic": synthetic, "edges": edges}
