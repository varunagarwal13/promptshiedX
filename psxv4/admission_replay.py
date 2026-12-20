"""Independently regenerate projections and repeat the exact and eight-word joins."""
import json

from psx3.development import verify
from psxv2.artifacts import canonical, sha
from psxv2.screen import shingles, variants

from .admission import OUT, projections, sealed_reference
from .coverage import write_record


def compare(items, reference):
    ids, raw, forms, grams = set(), set(), set(), set()
    groups = set(reference["groups"])
    binary = set(reference["native"])
    for (key, texts, paths, digests), _ in items:
        if key in ids or groups.intersection(paths) or binary.intersection(digests):
            raise ValueError("Duplicate root or source object")
        ids.add(key)
        raw.update(texts)
        for text in texts:
            forms.update(variants(text))
    for text in forms:
        grams.update(shingles(text,"eight"))
    matches = {"raw":0, "normal":0, "eight":0}
    for text in reference["texts"]:
        if text in raw:
            matches["raw"] += 1
        for form in variants(text):
            if form in forms:
                matches["normal"] += 1
            if not grams.isdisjoint(shingles(form,"eight")):
                matches["eight"] += 1
    if any(matches.values()):
        raise ValueError("Exact or eight-word overlap on independent replay")
    return matches


def run():
    receipt = json.loads((OUT / "round2_admission.json").read_bytes())
    expected = {item["id"]: item for item in receipt["accepted"]}
    all_regenerated = list(projections())
    regenerated = [item for item in all_regenerated if item[0][0] in expected]
    if {i[0]: r for i,r in regenerated} != expected:
        raise ValueError("Regenerated benign OCR or text projections differ")
    staging, bindings = sealed_reference()
    if bindings != receipt["staging_bindings"]:
        raise ValueError("Staged index drift")
    write_record("round2_projection_replay.json", {
        "regenerated_roots": len(all_regenerated),
        "admitted_roots": len(regenerated),
        "accepted_sha256": sha(canonical(sorted(expected))),
        "development": compare(regenerated, verify()),
        "sealed_staging": compare(regenerated, staging),
        "scope": "independent projection and exact/normalized/eight-shingle replay",
    })


if __name__ == "__main__":
    run()
