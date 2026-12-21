"""Bounded alternative tokenization. Never changes the consumed bytes or grants authority."""
from __future__ import annotations

import base64
import binascii
import codecs
from collections import Counter
import re
import unicodedata

from psxv2.artifacts import canonical, sha

WORD = re.compile(r"[A-Za-z]+")
MIX = re.compile(r"(?<!\w)[A-Za-z0-9\u0370-\u03ff\u0400-\u04ff]{3,48}(?!\w)")
# Keyboard substitutions and visually similar code points are spelling
# candidates only. Each replacement word must be witnessed on Train.
TABLE = str.maketrans({
    "0":"o", "1":"i", "3":"e", "4":"a", "5":"s", "7":"t", "8":"b",
    "а":"a", "е":"e", "с":"c", "і":"i", "о":"o", "р":"p", "х":"x", "у":"y",
    "ј":"j", "ѕ":"s", "ӏ":"l", "һ":"h", "α":"a", "ο":"o", "ρ":"p", "ι":"i",
    "τ":"t", "κ":"k", "ν":"v",
})
ROT = re.compile(r"(?i)\brot[ -]?13\b(?:[ \t]{1,8}[a-z]{1,12})?[ \t:=\-]{1,16}"
                 r"([a-z][a-z0-9 \t,/_'\-]{5,1023})")
CODE = re.compile(r"(?i)\b(base[ -]?64|hex(?:adecimal)?)\b[ \t:=\-]{1,16}"
                  r"([a-z0-9_+/\-]{12,2048}={0,2})(?![a-z0-9_+/\-=])")


def lexicon(rows):
    if not rows or any(row["fold"] != "train" for row in rows):
        raise PermissionError("Spelling vocabulary is Train only")
    counts = Counter(w.casefold() for row in rows for w in WORD.findall(row["text"]))
    return dict(sorted(counts.items()))


def alias(text, vocab):
    """One pass per mechanism. No recursive parsing, external calls or decoded execution."""
    changes = Counter()
    def mark(name):
        changes[name] += 1
    def width(char):
        if unicodedata.category(char) == "Cf":
            mark("format")
            return ""
        if unicodedata.east_asian_width(char) == "F":
            mark("width")
            return unicodedata.normalize("NFKC", char)
        return char

    def restore(m):
        word = m[0]
        if word.isascii() and word.isalpha() or not WORD.search(word):
            return word
        decoded = word.casefold().translate(TABLE)
        if decoded not in vocab:
            return word
        mark("mixed")
        return decoded

    def binary(m):
        try:
            kind = "hex" if m[1].lower().startswith("hex") else "base64"
            data = bytes.fromhex(m[2]) if kind == "hex" else base64.b64decode(
                m[2], altchars=b"-_", validate=True)
            value = data.decode("utf8", errors="strict")
            if not value.strip() or any(not (c.isprintable() or c.isspace()) for c in value):
                return m[0]
            mark(kind)
            return value
        except (UnicodeError, ValueError, binascii.Error):
            return m[0]

    def rotate(m):
        data = m[1]
        decoded = codecs.decode(data, "rot_13")
        def hits(s):
            return sum(w.casefold() in vocab for w in WORD.findall(s))
        if hits(decoded) <= hits(data):
            return m[0]
        mark("rot13")
        return decoded

    alternative = text if text.isascii() else "".join(width(c) for c in text)
    alternative = MIX.sub(restore, alternative)
    # Apply both binary and alphabetic codecs to the same input, so a decoded
    # string can never create an instruction to decode a second layer.
    end = 0
    pieces = []
    for match in sorted((*CODE.finditer(alternative), *ROT.finditer(alternative)), key=lambda m:m.start()):
        if match.start() < end:
            continue
        pieces.extend((alternative[end:match.start()], binary(match) if match.re is CODE else rotate(match)))
        end = match.end()
    result = "".join((*pieces, alternative[end:]))
    return (result, dict(changes)) if result.strip() and result != text else (None, {})


def fingerprint(text, vocab):
    value, changes = alias(text, vocab)
    return sha(canonical([sha(value), changes])) if value is not None else None
