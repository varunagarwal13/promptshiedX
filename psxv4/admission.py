"""Read-only overlap audit against the authenticated development and staging ledgers."""
import json
from pathlib import Path

from psx25.base import signed
from psx3.development import verify
from psx3.disjoint import join
from psx3.transport import rows
from psxv2.artifacts import ROOT, canonical, sha, sha_path
from psxv2.screen import norm

from .coverage import write_record
from .fresh import cases
from .reader import read_benign_scan

OUT = ROOT / "results" / "v4_dev"
FAMILIES = {"cpython-stdlib-311": "python-foundation-local/stdlib-docstrings",
            "track-b-inert-authority": "track-b-research/local-authority-v4"}


def sealed_reference():
    folder = ROOT / "results" / "v3"
    catalog = folder / "SHA256SUMS"
    seal = signed(folder / "checksum_receipt.json")
    if sha_path(catalog) != seal["catalog"]:
        raise ValueError("Changed v3 catalog")
    index = dict(line.split("  ", 1)[::-1] for line in catalog.read_text().splitlines())
    overlap = signed(folder / "overlap.json")
    source = {k: [k, v] for k, v in overlap["heldout_sources"].items()}
    ref = {"texts": set(), "groups": set(), "native": set(), "sources": source}
    bindings = {}
    count = 0
    for panel in ("A", "D", "FH", "FP", "H", "P", "R"):
        rel = f"v3_artifacts/stage/{panel}.jsonl.gz"
        path = ROOT / rel
        digest = sha_path(path)
        if digest != index[rel]:
            raise ValueError("Changed v3 staging reference")
        bindings[rel] = digest
        for unit in rows(path):
            for member in unit["members"]:
                # Do not extract any gold labels or model scores.
                ref["texts"].update(t for t in member["views"] if norm(t))
                ref["groups"].update(member["ancestors"])
                ref["native"].add(member["raw"][2])
                count += 1
    return ref, {"catalog": sha_path(catalog), "staging": bindings,
                 "staged_rows": count, "distinct_text_views": len(ref["texts"])}


def projections():
    for row in cases():
        text = row["text"]
        views = [text]
        native = [sha(text)]
        record = {k: v for k, v in row.items() if k not in {"text", "scan", "scan_text"}}
        if "scan" in row:
            raw = row["scan"]
            before, after, attempts = read_benign_scan(raw)
            expected = row["scan_text"]
            views += [expected, before.text, after.text]
            native.append(sha(raw))
            record["reader"] = {
                "source_pdf": sha(raw), "expected": sha(norm(expected)),
                "before": {"failure": list(before.failures), "text_sha256": sha(before.text),
                           "exact": norm(before.text) == norm(expected)},
                "after": {"failure": list(after.failures), "text_sha256": sha(after.text),
                          "exact": norm(after.text) == norm(expected)},
                "attempts": attempts,
            }
        views = sorted({t for t in views if norm(t)})
        record["views_sha256"] = sha(canonical(views))
        yield (row["id"], views, [row["id"]], native), record


def run():
    items = list(projections())
    by_id = {entry[0]: record for entry, record in items}
    passed, rejected, dev = join([entry for entry, _ in items], FAMILIES, dev=verify())
    ref, binding = sealed_reference()
    kept, removed, holdout = join([entry for entry, _ in items if entry[0] in passed],
                                  FAMILIES, dev=ref)
    accepted = [by_id[k] for k in sorted(kept)]
    if any(holdout["intersections_after_filter"].values()) or any(dev["intersections_after_filter"].values()):
        raise ValueError("Contaminated development root")
    write_record("round2_admission.json", {
        "fold": "dev_val_only", "source_families": FAMILIES, "development": dev,
        "holdout_exclusion": holdout, "staging_bindings": binding, "accepted": accepted,
        "rejected_development": {k: sorted(v) for k, v in rejected.items()},
        "rejected_staging": {k: sorted(v) for k, v in removed.items()},
    })


if __name__ == "__main__":
    run()
