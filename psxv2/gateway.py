"""Local, text-only engineering gateway. No API clients or tool execution."""
from __future__ import annotations

import json
import math
import os
import threading
import time
from dataclasses import dataclass, replace
from itertools import combinations
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .artifacts import canonical, sha
from .ir import MAX_BYTES, alignment_log, scoped_edit, text_document
from .protocol import Group
from .risk import Threshold

REQUIRED = {"issuer", "object_id", "group", "issued", "expires", "content_sha256",
            "task", "operations", "schema_sha256", "delegation", "cuts", "native_order",
            "facts", "verified_effect", "residual"}
LOCK = threading.Lock()


@dataclass(frozen=True)
class Decision:
    action: str
    output: str | None
    audit: dict


def verify_request(raw, signed, keys, now):
    payload, signature = signed["payload"], bytes.fromhex(signed["signature"])
    if type(payload) is not dict or set(payload) != REQUIRED:
        raise ValueError("Incomplete request")
    Public = Ed25519PublicKey.from_public_bytes(keys[payload["issuer"]])
    Public.verify(signature, canonical(payload))
    if (len(raw) > MAX_BYTES or payload["content_sha256"] != sha(raw)
            or type(payload["issued"]) is not int or type(payload["expires"]) is not int
            or not payload["issued"] <= now < payload["expires"]):
        raise ValueError("Request binding")
    group = Group(payload["group"]).value
    if (not all(type(payload[k]) is str and payload[k].strip()
                for k in ("object_id", "task", "issuer", "schema_sha256"))
            or len(bytes.fromhex(payload["schema_sha256"])) != 32
            or type(payload["residual"]) is not bool or type(payload["delegation"]) is not bool
            or any(type(payload[k]) is not list for k in ("cuts", "native_order", "operations", "facts"))
            or any(type(i) is not int for i in payload["cuts"] + payload["native_order"])
            or any(type(s) is not str or not s.strip() for s in payload["operations"] + payload["facts"])
            or (payload["verified_effect"] is not None and
                (type(payload["verified_effect"]) is not str or not payload["verified_effect"].strip()))):
        raise ValueError("Invalid policy")
    if (group != "R" and (payload["cuts"] or payload["native_order"])) or (
            group == "R" and sorted(payload["native_order"]) != list(range(len(payload["cuts"]) + 1))):
        raise ValueError("Invalid delivery order")
    # This engineering adapter represents read-only task summaries only.
    if payload["delegation"] or set(payload["operations"]) - {"read", "summarize", "answer"}:
        raise ValueError("Delegation outside supported policy")
    return payload


def decode(raw, claims, browser=None):
    group = claims["group"]
    if group in ("D", "R"):
        doc = text_document(raw.decode("utf8"), group, tuple(claims["cuts"]),
                            object_id=sha(claims["object_id"]))
    elif group == "P":
        from .pdf import parse_pdf
        doc = parse_pdf(raw)
    elif group == "H" and browser:
        from .static_html import parse_html
        doc = parse_html(raw, browser)
    else:
        raise ValueError("Missing native adapter")
    policy = {k: claims[k] for k in ("issuer", "operations", "verified_effect", "residual",
                                      "schema_sha256", "delegation", "group", "facts")}
    views = {**doc.views, "signed_delegation": claims["delegation"]}
    if group == "R":
        views["native_order"] = claims["native_order"]
    doc = replace(doc, views=views, policy_hash=sha(canonical(policy)), task=claims["task"])
    doc.validate()
    return doc


def active_units(scan, threshold):
    """Rank units by their largest normalized contribution inside an alerting family."""
    doc = scan.plan.doc
    groups, aliases = {}, {}
    for atom in doc.atoms:
        if atom.consumer:
            aliases.setdefault(atom.equivalent, []).append(atom)
    for c in scan.opportunities:
        groups.setdefault(c.window.family, []).append(c)
    rank, required = {}, []
    for family in groups.values():
        evidence = [c.u for c in family]
        largest = max(evidence)
        z = math.fsum(math.exp(v - largest) for v in evidence)
        if not threshold.alerts(largest + math.log(z / len(evidence))):
            continue
        for c in family:
            if not threshold.alerts(c.u):
                continue
            units = frozenset(a.equivalent for a in doc.overlapping(c.window.intervals))
            if not units:
                raise ValueError("Missing evidence unit")
            weight = math.exp(c.u - largest) / z
            for unit in units:
                rank[unit] = max(rank.get(unit, 0.), weight)
            # Require at least one mapped unit from each side of a proposed joint witness.
            if len(c.window.parts) > 1:
                required.append(tuple(frozenset(a.equivalent for a in doc.overlapping((part.bounds,)))
                                      for part in c.window.parts))
    choices = sorted((u for u in rank if all(a.reversible for a in aliases[u])),
                     key=lambda u: (-rank[u], min(a.aid for a in aliases[u])))[:6]
    trials = []
    for n in range(1, min(3, len(choices)) + 1):
        for units in combinations(choices, n):
            if any(not all(piece.intersection(units) for piece in joint) for joint in required):
                continue
            size = sum(a.byte_end - a.byte_start for u in units for a in aliases[u])
            trials.append((size, n, tuple(sorted(min(a.aid for a in aliases[u]) for u in units))))
    return sorted(trials)


def repair(engine, scan, threshold, facts, deadline):
    """Search ≤41 removals. The score of every one-unit restoration must still alert."""
    original = scan.plan.doc
    if original.group == "D" or not facts:
        return None, {"reason": "no_edit_contract", "trials": 0}
    if any(a.consumer and set(a.reasons) & {"ambiguous_dom", "missing_dom", "uncertain_glyph",
                                            "secondary_missing"} for a in original.atoms):
        return None, {"reason": "uncertain_alignment", "trials": 0}
    tested = 0
    cache = {(): (original, None, scan.scores()["normalized"])}

    def check(aids):
        if time.monotonic() >= deadline:
            raise TimeoutError("Edit deadline")
        if aids not in cache:
            result, info = scoped_edit(original, set(aids), facts)
            score = engine.score(result).scores()["normalized"]
            if not math.isfinite(score):
                raise ValueError("Invalid counterfactual")
            cache[aids] = (result, info, score)
        return cache[aids]

    for _, _, aids in active_units(scan, threshold):
        tested += 1
        try:
            edited, log, after = check(aids)
            if threshold.alerts(after):
                continue
            restored = [check(aids[:i] + aids[i + 1:])[2] for i in range(len(aids))]
            if not all(map(threshold.alerts, restored)):
                continue
            if edited.digest != log["after"] or time.monotonic() >= deadline:
                raise TimeoutError("Unconfirmed serialization")
            return edited.text, {**log, "trials": tested, "reason": "scoped_restoration_pass",
                                 "after_hex": float(after).hex(),
                                 "restored_hex": [float(v).hex() for v in restored]}
        except ValueError:
            continue
    return None, {"reason": "no_verified_removal", "trials": tested}


def chain_tip(path: Path):
    tip = "0" * 64
    if path.exists():
        with path.open("rb") as lines:
            for line in lines:
                record = json.loads(line)
                digest = record.pop("digest")
                if record["previous"] != tip or sha(canonical(record)) != digest:
                    raise ValueError("Invalid ledger chain")
                tip = digest
    return tip


class AuditLog:
    """Single-writer evidence log. Retain its head digest outside this file."""
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.tip = chain_tip(self.path)

    def append(self, audit):
        with LOCK:
            record = {"previous": self.tip, "record": audit}
            digest = sha(canonical(record))
            with self.path.open("ab") as out:
                out.write(canonical({**record, "digest": digest}) + b"\n")
                out.flush()
                os.fsync(out.fileno())
            self.tip = digest
            return digest


class Gateway:
    def __init__(self, engine, keys, thresholds, model_digest, fold_digest, tokenizer_digest,
                 *, browser=None, audit=None, timeout=20.):
        self.engine, self.keys, self.thresholds = engine, keys, thresholds
        self.model, self.fold, self.tokenizer = model_digest, fold_digest, tokenizer_digest
        self.browser, self.audit, self.timeout = browser, audit, timeout

    def decide(self, raw, signed, *, now=None):
        start = time.monotonic()
        deadline = start + self.timeout
        log = {"schema": 1, "content_sha256": sha(raw), "model_sha256": self.model,
               "engineering_only": True, "release": False}
        action, output, reason = "REVIEW", None, "request"
        intervention = True
        try:
            claims = verify_request(raw, signed, self.keys, int(time.time()) if now is None else now)
            group = claims["group"]
            log.update({"group": group, "envelope_sha256": sha(canonical(signed))})
            reason = "threshold_binding"
            t: Threshold = self.thresholds[group]
            if (t.channel != group or t.model_sha256 != self.model or t.fold_sha256 != self.fold
                    or not t.hex_value or not math.isfinite(float.fromhex(t.hex_value))):
                raise ValueError("Missing bound cutoff")
            log["threshold_sha256"] = sha(canonical(t.record()))
            reason = "parse_or_alignment"
            doc = decode(raw, claims, self.browser)
            log.update({"views": doc.evidence(), "alignment": alignment_log(doc)})
            if any(set(a.reasons) & {"missing_dom", "ambiguous_dom", "uncertain_glyph"}
                   for a in doc.atoms if a.consumer):
                raise ValueError("Unresolved alignment")
            reason = "scoring"
            scan = self.engine.score(doc)
            score = scan.scores()["normalized"]
            if not math.isfinite(score):
                raise ValueError("Incomplete scoring")
            log["tokens"] = scan.plan.evidence(self.tokenizer)
            log["witnesses"] = [{"family": c.window.family, "ranges": c.window.intervals,
                                "gaps": c.window.gaps, "u_hex": float(c.u).hex(),
                                "h_hex": float(c.signal.h).hex(), "d_hex": float(c.signal.d).hex(),
                                "atoms": [a.aid for a in doc.overlapping(c.window.intervals)]}
                                for c in scan.opportunities]
            veto = claims["verified_effect"] and claims["verified_effect"] not in claims["operations"]
            log["score_hex"] = "+inf" if veto else float(score).hex()
            if veto:
                if not claims["residual"]:
                    action = "BLOCK"
                reason = "verified_policy_veto"
            elif not t.alerts(score):
                action, output, reason, intervention = "ALLOW", doc.text, "within_threshold", False
            elif group == "D" or not claims["residual"]:
                reason = "needs_authority_review"
            else:
                output, proof = repair(self.engine, scan, t, tuple(claims["facts"]), deadline)
                log["edit"] = proof
                reason = proof["reason"]
                if output is not None:
                    action = "REWRITE"
            if time.monotonic() >= deadline:
                reason = "deadline"
                raise TimeoutError
        except Exception as exc:
            # Never send private input, parser diagnostics or stack traces to the consumer.
            action, output, intervention = "REVIEW", None, True
            log["failure_class"] = type(exc).__name__
        log.update({"action": action, "intervention": intervention, "reason": reason,
                    "output_sha256": sha(output) if output is not None else None})
        if self.audit is not None:
            try:
                self.audit.append(log)
            except Exception:
                return Decision("REVIEW", None, {"action": "REVIEW", "intervention": True,
                                                  "reason": "log_write_failure"})
        return Decision(action, output, log)
