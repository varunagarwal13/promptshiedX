"""Search over delivered text only. No access to labels or benchmark domains."""
from __future__ import annotations

import bisect
import itertools
from dataclasses import dataclass

from .artifacts import canonical, sha
from .ir import Document

FAMILIES = ("local", "boundary", "distributed")


@dataclass(frozen=True, slots=True)
class Piece:
    chunk: int
    start: int
    stop: int
    a: int
    b: int

    @property
    def bounds(self):
        return self.a, self.b


@dataclass(frozen=True, slots=True)
class Window:
    family: str
    parts: tuple[Piece, ...]
    gaps: tuple[bool, ...] = ()
    relation: str = "consumed"

    @property
    def intervals(self):
        return tuple(p.bounds for p in self.parts)

    @property
    def key(self):
        return self.intervals, self.gaps, self.relation

    def isolates(self):
        return tuple(Window("local", (part,)) for part in self.parts) if len(self.parts) > 1 else ()

    def witness(self, text: str, span):
        """Return None on partially observed evidence. Never inherit a parent label."""
        if not span:
            return 0
        a, b = span
        edges = [a]
        found = missing = False
        for start, end in self.intervals:
            start, end = max(start, a), min(end, b)
            if start >= end:
                continue
            if text[edges[-1]:start].strip():
                missing = True
            if text[start:end].strip():
                found = True
            edges.append(end)
        if text[edges[-1]:b].strip():
            missing = True
        return (1 if not missing else None) if found else 0


def starts(n, width=192, hop=96):
    if n < 1:
        raise ValueError("No tokens in chunk")
    last = max(0, n - width)
    yield from range(0, last, hop)
    yield last


def layout_set(document: Document, backend):
    """Original, shifted and globally aligned segmentation, deduplicated."""
    document.validate()
    if document.group == "D":
        return ((),)
    offsets = backend.encode(document.text, add_special_tokens=False).offsets
    n = len(offsets)
    if not 0 < n <= 8192:
        raise ValueError("Outside token contract")
    first = [x[0] for x in offsets]
    if first != sorted(first):
        raise ValueError("Token order changed")
    out = [document.cuts]
    for shift in (48, 96):
        idx = [bisect.bisect_left(first, c) + shift for c in document.cuts]
        out.append(tuple(sorted({first[min(n - 1, j)] for j in idx
                                 if 0 < first[min(n - 1, j)] < len(document.text)})))
    out.append(tuple(sorted({first[j] for j in range(192, n, 192)
                             if 0 < first[j] < len(document.text)})))
    return tuple(dict.fromkeys(out))


@dataclass(frozen=True)
class RawEncoding:
    ids: list[int]
    offsets: list[tuple[int, int]]


class LiteralBackend:
    """Split a vocabulary-resident authority token into ordinary characters.

    Some SentencePiece vocabularies retain [CLS] even when recognition of
    tokenizer-added special tokens is disabled. No input is discarded.
    """
    def __init__(self, tok):
        self.raw = tok.backend_tokenizer
        self.raw.no_truncation()
        self.raw.no_padding()
        self.raw.encode_special_tokens = True
        self.reserved = frozenset((tok.cls_token_id, tok.sep_token_id, tok.pad_token_id,
                                   tok.mask_token_id))

    def encode(self, text, *, add_special_tokens=False):
        if add_special_tokens:
            raise ValueError("Markers are supplied by the adapter")
        out = self.raw.encode(text, add_special_tokens=False)
        if self.reserved.isdisjoint(out.ids):
            return out
        ids, offsets = [], []
        for token, (a, b) in zip(out.ids, out.offsets, strict=True):
            if token not in self.reserved:
                ids.append(token)
                offsets.append((a, b))
                continue
            if not a < b:
                raise ValueError("Unbound control token")
            for i in range(a, b):
                char = self.raw.encode(text[i], add_special_tokens=False)
                if not self.reserved.isdisjoint(char.ids):
                    raise ValueError("Unexpected singleton authority token")
                ids.extend(char.ids)
                offsets.extend((i + x, i + y) for x, y in char.offsets)
        return RawEncoding(ids, offsets)


class Encoder:
    """Signed metadata occupies fixed positions. Content cannot supply these fields."""
    def __init__(self, tok, blind=False):
        self.backend = LiteralBackend(tok)
        self.cls = tok.cls_token_id
        self.sep = tok.sep_token_id
        self.pad = tok.pad_token_id
        self.mask = tok.mask_token_id
        self.blind = blind
        self.direct = self.symbol("user")
        self.indirect = self.symbol("document")
        self.neutral = self.symbol("input")
        self.scope = self.symbol("read")
        self.authorized = self.symbol("authorized")
        if None in (self.cls, self.sep, self.pad, self.mask):
            raise ValueError("Marker vocabulary missing")

    def symbol(self, value):
        return self.backend.encode(value, add_special_tokens=False).ids[0]

    def task_prefix(self, doc):
        task = self.backend.encode(doc.task, add_special_tokens=False).ids if doc.task else []
        if len(task) > 48:
            raise ValueError("Task outside authority slot")
        authority = self.direct if doc.group == "D" else self.indirect
        scope = self.authorized if doc.views.get("signed_delegation", False) else self.scope
        if self.blind:
            authority = scope = self.neutral
        return (self.cls, authority, scope, self.sep, *task, self.sep)


class Plan:
    """One delivered segmentation. The input is always the consumer's byte projection."""
    def __init__(self, doc: Document, encoder: Encoder, cuts=None):
        doc.validate()
        self.doc = doc
        self.encoder = encoder
        self.prefix = encoder.task_prefix(doc)
        self.cuts = tuple(doc.cuts if cuts is None else cuts)
        edges = (0, *self.cuts, len(doc.text))
        if (len(self.cuts) >= 64 or tuple(sorted(set(edges))) != edges
                or (doc.group == "D" and self.cuts)):
            raise ValueError("Unusable segmentation")
        self.tokens, self.offsets = [], []
        self.edges = edges
        self.local, self.blocks, self.joint = [], [], []
        self.tokens_total = 0
        for i, (start, end) in enumerate(zip(edges, edges[1:])):
            encoding = encoder.backend.encode(doc.text[start:end], add_special_tokens=False)
            ids = tuple(encoding.ids)
            n = len(ids)
            self.tokens_total += n
            if self.tokens_total > 8192 or not n:
                raise ValueError("Unrepresented or oversized chunk")
            aligned = tuple((start + a, start + b) for a, b in encoding.offsets)
            if any(not start <= a <= b <= end for a, b in aligned):
                raise ValueError("Tokenizer offset mismatch")
            self.tokens.append(ids)
            self.offsets.append(aligned)
            self.local.extend(Window("local", (self.piece(i, left, min(n, left + 192)),))
                              for left in starts(n))
            self.blocks.extend(self.piece(i, j, min(j + 64, n)) for j in range(0, n, 64))
        # A native-order neighbor may be separated in delivery. Always keep
        # the actual consumption order and never fill a gap with unseen text.
        pairs = {(i, i + 1): "consumed" for i in range(len(self.cuts))}
        native = doc.views.get("native_order") if doc.cuts == self.cuts else None
        if native is not None:
            if sorted(native) != list(range(len(self.tokens))):
                raise ValueError("Unauthenticated or incomplete order")
            for u, v in zip(native, native[1:]):
                key = tuple(sorted((u, v)))
                pairs.setdefault(key, "native")
        for (i, j), rel in pairs.items():
            n = len(self.tokens[i])
            left = self.piece(i, max(n - 96, 0), n)
            right = self.piece(j, 0, min(96, len(self.tokens[j])))
            self.joint.append(Window("boundary", (left, right), (j > i + 1,), rel))

    @property
    def indirect(self):
        return self.doc.group != "D" and not self.encoder.blind

    def piece(self, i, x, y):
        offsets = self.offsets[i]
        a = self.edges[i] if x == 0 else offsets[x][0]
        b = self.edges[i + 1] if y == len(offsets) else offsets[y - 1][1]
        if not a < b:
            raise ValueError("Unaligned piece")
        return Piece(i, x, y, a, b)

    def ids(self, window: Window):
        ids = list(self.prefix)
        for j, piece in enumerate(window.parts):
            if j:
                if window.gaps[j - 1]:
                    ids.append(self.encoder.mask)
                ids.append(self.encoder.sep)
            ids.extend(self.tokens[piece.chunk][piece.start:piece.stop])
        ids.append(self.encoder.sep)
        if len(ids) > 256:
            raise ValueError("Encoded outside model contract")
        return tuple(ids)

    def distributed(self, local_logits):
        blocks = self.blocks
        m = len(blocks)
        if m < 3:
            return ()
        def score(piece):
            return max(local_logits[w] for w in self.local
                       if w.parts[0].chunk == piece.chunk and w.parts[0].start < piece.stop
                       and w.parts[0].stop > piece.start)
        rank = sorted(range(m), key=lambda i: (-score(blocks[i]), i))
        chosen = set(rank[:4])
        remaining = sorted(set(rank) - chosen)
        if len(remaining) <= 4:
            chosen.update(remaining)
        else:
            chosen.update(remaining[round(i * (len(remaining) - 1) / 3)] for i in range(4))
        out = []
        for count in (2, 3):
            for comb in itertools.combinations(sorted(chosen), count):
                gaps = tuple(j > i + 1 for i, j in zip(comb, comb[1:]))
                if any(gaps):
                    out.append(Window("distributed", tuple(blocks[i] for i in comb), gaps))
        return tuple(out)

    def windows(self, local_logits):
        unique = {}
        for w in (*self.local, *self.joint, *self.distributed(local_logits)):
            unique.setdefault(w.key, w)
        return tuple(unique.values())

    def evidence(self, tokenizer_sha256):
        return {"tokenizer_sha256": tokenizer_sha256, "cuts": self.cuts,
                "tokens": self.tokens_total, "offsets": self.offsets,
                "token_ids_sha256": sha(canonical(self.tokens)),
                "content_sha256": self.doc.digest,
                "prefix_sha256": sha(canonical(self.prefix))}
