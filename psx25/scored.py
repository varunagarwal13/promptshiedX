"""Digest-verified paired scoring ledgers for calibration and assessment."""
from __future__ import annotations

from psxv2.artifacts import sha_path
from psxv2.ledger import jsonlines, write_lines
from psxv2.observations import case_id, cases, key

from .base import ROLES, STORE, check, signed
from .fit import FIT_MAPS
from .fusion import METHODS, recipe, scores
from .generate import INPUTS, aligned, proof
from .train import digest_lines


def path(role):
    if role not in ("threshold", "report"):
        raise PermissionError("Unknown score destination")
    return STORE / "scores" / (ROLES[role] + ".jsonl")


def evidence(role):
    path(role)
    return {k: proof(role, k) for k in INPUTS}


def projected(rows, role):
    spec = recipe()
    maps = signed(FIT_MAPS)["maps"]
    for _, sample in aligned(rows, role):
        yield scores(sample, maps, spec)


def score_file(rows, role, *, replay=False):
    dest = path(role)
    if replay or dest.exists():
        stats = digest_lines(projected(rows, role))
        check(stats["sha256"] == sha_path(dest), "Mismatched decision scores")
    else:
        stats = write_lines(dest, projected(rows, role))
    check(stats["count"] == sum(1 for _ in cases(rows)), "Incomplete score ledger")
    return stats


def pairs(rows, role, stats):
    location = path(role)
    check(stats["sha256"] == sha_path(location), "Score digest")
    seen = set()
    for (r, mode), result in zip(cases(rows), jsonlines(location), strict=True):
        check(result["fold"] == ROLES[role] and key(result) not in seen and result["views"]
              and all(result[k] == v for k, v in case_id(r, mode).items())
              and all(set(v["scores"]) == set(METHODS) for v in result["views"]),
              "Wrong fold, score, key, case, method or row identity")
        seen.add(key(result))
        yield r, result
    check(len(seen) == stats["count"] and stats["sha256"] == sha_path(location),
          "Incomplete or changing panel")
