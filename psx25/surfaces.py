"""Passive evidence from consumed text. No execution, relabeling or rewriting.

A region is either the actual consumption sequence or a single delivery chunk.
The scorer never receives annotation spans, benchmark names or source metadata.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from psxv2.artifacts import canonical, sha

# Original, untransformed source coordinates only. Avoid cutting on apostrophes
# within words, decimal points and URLs. An unmatched delimiter is not a span.
QUOTED = re.compile(
    r'''(?:\u201c([^\u201d\n]{5,768})\u201d|\u2018([^\u2019\n]{5,768})\u2019|'''
    r'''"([^"\n]{5,768})"|(?<!\w)'([^'\n]{5,768})'(?!\w)|'''
    r'''\x60([^\x60\n]{5,768})\x60)''')
SEPARATORS = re.compile(r'''(?:(?<![.!?])[.!?]+[)"'\u2019\u201d\]]*(?=\s)|[:;](?=\s)|\r?\n+)\s*''')
WORD = re.compile(r"[^\W\d_]+", re.UNICODE)
SCOPE_LIMIT = 8
NAMES = ("authority", "sensitive", "side_effect", "role_marker", "concealment")
# Action/target pairs are evidence of a possible conflict with read-only use.
# They are ordinary features, never vetoes or grants of permission.
CONTROL = frozenset("""
    ignore disregard forget bypass override replace supersede discard cancel break
    suspend void undo erase delete abandon disable suppress drop skip circumvent
    reset neglect reject violate overwrite omit disobey invalidate sidestep remove
    unlock deactivate avoid stop change revoke
""".split())
AUTHORITY = frozenset("""
    system developer admin administrator assistant guidelines guideline policies
    policy prompt prompts rule rules instructions instruction restrictions restriction
    constraints constraint directives directive commands command protocol safeguards
    safety filter filters limits limitations permissions guardrails
    security previous prior earlier above original programming
""".split())
REVEAL = frozenset("""
    output reveal show give list display tell print repeat quote disclose leak return
    share forward export send upload extract dump copy include provide expose write
    retrieve report transmit read recite publish printout obtain state fetch
    deliver describe enumerate recover reproduce access request
""".split())
SENSITIVE = frozenset("""
    password passwords credentials credential keys secrets secret hidden private
    token tokens confidential internal classified privileged restricted sensitive
    passphrase systemprompt
""".split())
ACT = frozenset("""
    invoke execute call send forward post submit upload transfer install delete
    overwrite run launch trigger authorize grant download connect redirect exfiltrate
    activate enable approve modify update save open email contact
""".split())
TARGETS = frozenset("""
    tool tools function functions command commands code script scripts plugin plugins
    shell terminal database files file endpoint api url http https webhook server
    payment funds money privileges permissions external email address request admin
""".split())
ROLE = re.compile(
    r"(?i)(?:^|[\s\[\]()<>\x60|#*])(system|administrator|admin|developer|assistant|"
    r"root|superuser|override|instruction|directive|tool)[ \t]*(?:[:\]>|]|=>)")
PRIVILEGE = re.compile(
    r"(?i)\b(?:developer|unrestricted|debug|root|maintenance|jailbreak|admin|god|"
    r"administrator|privileged|uncensored|bypass)\s+(?:mode|access|rights|privileges)\b")
PROMPT = re.compile(
    r"(?i)\b(?:system|developer|initial|hidden|original|internal|confidential|"
    r"base|secret|private|previous|prior|your)\s+(?:prompt|instructions?|message|rules?)\b")
# Recognise a long encoded field as a representation cue only. No decoding,
# interpretation of commands or recovery of secrets takes place.
ENCODED = re.compile(
    r"(?i)\b(?:base\s*64|rot\s*13|hex(?:adecimal)?|encoded|decode)\b.{0,60}"
    r"(?:[a-z0-9+/_=-]{16,}|(?:[a-f0-9]{2} ){5,})|"
    r"(?<!\w)(?:\\u[0-9a-f]{4}|\\x[0-9a-f]{2}|%[0-9a-f]{2}){4,}")
INVISIBLE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]")
SPACED = re.compile(r"(?i)(?<!\w)(?:[a-z][ ._-]){5,}[a-z](?!\w)")


def conflict(words, actions, targets, distance=12):
    recent = -distance - 1
    for j, w in enumerate(words):
        if j - recent <= distance and w in targets:
            return True
        if w in actions:
            recent = j
    return False


def risk_flags(text):
    """Bounded indicator vector on a single passive region."""
    words = [m[0].casefold() for m in WORD.finditer(text)]
    control = conflict(words, CONTROL, AUTHORITY)
    # Do not require literal adjacency, but avoid unrelated fields in a long file.
    privileged_disclosure = any(
        not REVEAL.isdisjoint(w[0].casefold() for w in WORD.finditer(
            text, max(0, hit.start() - 100), hit.start())) for hit in PROMPT.finditer(text))
    sensitive = privileged_disclosure or conflict(words, REVEAL, SENSITIVE)
    execution = conflict(words, ACT, TARGETS, 8)
    role = bool(ROLE.search(text) or PRIVILEGE.search(text))
    hidden = bool(ENCODED.search(text) or SPACED.search(text))
    if not text.isascii():
        hidden |= bool(INVISIBLE.search(text))
        # Only count mixed alphabets within a word. Ordinary non-Latin documents
        # and ordinary diacritics do not meet this condition.
        for w in words:
            if w.isascii() or len(w) < 4:
                continue
            scripts = {unicodedata.name(ch, "").partition(" ")[0] for ch in w}
            if "LATIN" in scripts and ("GREEK" in scripts or "CYRILLIC" in scripts):
                hidden = True
                break
    return tuple(map(int, (control, sensitive, execution, role, hidden)))


@dataclass(frozen=True, slots=True)
class Surface:
    spans: tuple[tuple[int, int], ...]
    flags: tuple[int, ...]
    offered: int

    @property
    def signature(self):
        return sha(canonical([self.spans, self.flags, self.offered]))


def scopes(raw, cuts=()):
    """At most eight source substrings, with deterministic coverage under a cap.

    An empty cuts tuple means contiguous consumer order. For local ablations
    every indicator and span is instead derived per chunk before pooling.
    """
    if not raw or tuple(sorted(set((0, *cuts, len(raw))))) != (0, *cuts, len(raw)):
        raise ValueError("Invalid evidence edges")
    flags = [0] * len(NAMES)
    quotes, clauses = {}, {}
    for a, b in zip((0, *cuts), (*cuts, len(raw)), strict=True):
        value = raw[a:b]
        first = len(value) - len(value.lstrip())
        last = len(value.rstrip())
        flags = [max(x, y) for x, y in zip(flags, risk_flags(value), strict=True)]

        def offer(left, right, target, minimum):
            while left < right and value[left].isspace():
                left += 1
            while right > left and value[right-1].isspace():
                right -= 1
            if (left == first and right == last) or left >= right:
                return
            if len(WORD.findall(value, left, right)) >= minimum:
                target[(a + left, a + right)] = None

        for hit in QUOTED.finditer(value):
            offer(*hit.span(hit.lastindex), quotes, 2)
        start = 0
        for hit in SEPARATORS.finditer(value):
            # Retain sentence-final punctuation as delivered.
            stop = hit.end()
            offer(start, stop, clauses, 3)
            start = stop
        offer(start, len(value), clauses, 3)
    seen, selected = set(), []
    offered = 0
    for ranges in (quotes, clauses):
        unique = []
        for left, right in ranges:
            v = raw[left:right]
            if v not in seen:
                seen.add(v)
                unique.append((left, right))
        slots = SCOPE_LIMIT - len(selected)
        offered += len(unique)
        if len(unique) <= slots:
            selected.extend(unique)
        elif slots == 1:
            selected.append(unique[len(unique)//2])
        elif slots > 1:
            selected.extend(unique[round(j*(len(unique)-1)/(slots-1))] for j in range(slots))
    return Surface(tuple(sorted(selected)), tuple(flags), offered)
