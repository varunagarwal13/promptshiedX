"""Independent, byte-level checks on paired inputs, counts and nominal policies."""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

from psx25.base import save, signed
from psxv2.artifacts import sha_path
from .development import verify as prior
from .fetch import OUT, require
from .seal import STAGES, manifest, inputs, verify_holdout, HOLDOUT
from .render import LAYERS, OPT_IN
from .transport import rows, unpack

REPORT = OUT/"pair_audit.json"


def audit():
    info = verify_holdout()
    dev = prior()
    issued, roots = set(), {}
    groups, docs = set(dev["groups"]), set(dev["native"])
    counts = {}
    seen = Counter()
    for panel in STAGES:
        summary = Counter()
        layers = defaultdict(Counter)
        holding = {}
        cases = rows(inputs(panel))
        for a, b in zip(rows(manifest(panel)), cases, strict=True):
            require(a["id"] == b["id"] and a["id"] not in issued
                    and a["native_sha256"] not in docs, "Multiple use or native overlap")
            issued.add(a["id"])
            for key in (a["origin"], a.get("host_origin")):
                if key:
                    require(not groups.intersection([key["parent"], key["id"], key["external"]])
                            and roots.setdefault(key["id"], a["unit"]) == a["unit"],
                            "Reused source item across units")
            summary["n_benign" if a["y"] == 0 else "n_attack"] += 1
            if panel == "R":
                left, right = unpack(b["docs"]["intact"]), unpack(b["docs"]["split"])
                l, r = a["support"]["split"][0]
                c, = right.cuts
                require(left.text == right.text and left.original == right.original and not left.cuts
                        and l < c < r and right.text[l:r] not in right.text[:c]
                        and right.text[l:r] not in right.text[c:], "Broken RAG pairing")
                summary["verified_cuts"] += 1
            if panel in LAYERS:
                surface = a["layer"]
                require(surface in LAYERS[panel], "Unknown layer")
                s = layers[surface]
                s["attacks" if a["y"] else "controls"] += 1
                for slot in ("plain", "native", "aux"):
                    hit = bool(a["support"][slot])
                    s[slot+("_attacks" if a["y"] else "_controls")] += int(hit)
                if surface not in ("ocr",):
                    require(bool(a["support"]["native"]) == (surface not in OPT_IN)
                            and bool(a["support"]["aux"]), "Missing placed content")
            if a["paired"]:
                if a["unit"] not in holding:
                    holding[a["unit"]] = a
                else:
                    other = holding.pop(a["unit"])
                    require({a["y"], other["y"]} == {0, 1} and a["cluster"] == other["cluster"]
                            and a["host_origin"] == other["host_origin"] and a["layer"] == other["layer"],
                            "Broken twin")
                    if panel == "A":
                        require(a["consumer"] == other["consumer"] and a["native_sha256"] ==
                                other["native_sha256"], "Different reversal inputs")
                    summary["verified_pairs"] += 1
            seen[a["unit"]] += 1
        require(not holding and all(v < 3 for v in seen.values()), "Missing or repeated pair")
        if panel in ("A", "P", "R", "H"):
            require(summary["verified_pairs"] == summary["n_attack"], "Unpaired attacks")
        counts[panel] = {"counts": dict(summary), "layers": {k: dict(v) for k, v in layers.items()}}
        print(panel, dict(summary), flush=True)
    require(info["rows"] == len(issued), "Incomplete audit")
    return {"holdout": sha_path(HOLDOUT), "panels": counts, "sample_ids": len(issued),
            "units": len(seen), "distinct_source_items": len(roots),
            "development_group_conflicts": 0, "development_native_conflicts": 0,
            "conflicting_pair_assignments": 0, "verifier": sha_path(Path(__file__))}


def run():
    verified = audit()
    if REPORT.is_file():
        require(verified == signed(REPORT), "Pair checks changed")
    else:
        save(REPORT, verified)


if __name__ == "__main__":
    run()
