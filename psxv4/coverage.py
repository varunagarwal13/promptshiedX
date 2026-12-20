"""Census exact text pairs within the signed validation manifest."""
import argparse

from psx25.base import get_rows, signed
from psxv2.artifacts import canonical, sha, sha_path, ROOT
from psxv2.ledger import commitments


def prior_overlap_receipt():
    directory = ROOT / "results" / "v3"
    dev_path = directory / "development.json"
    overlap_path = directory / "overlap.json"
    dev, overlap, holdout = map(signed, (dev_path, overlap_path, directory / "holdout.json"))
    if (
        dev["commitments"] != commitments()
        or dev["counts"] != overlap["development"]
        or dev["total"] != 84154
        or overlap["dependencies"]["development"] != sha_path(dev_path)
        or holdout["proof"] != sha_path(overlap_path)
        or overlap["source_intersections"] != 0
        or any(overlap["intersections_after_filter"].values())
    ):
        raise ValueError("Prior receipt does not bind these development inputs")
    write_record("prior_overlap_receipt.json", {
        "scope": "prior signed exclusion receipt only",
        "development_receipt_sha256": sha_path(dev_path),
        "overlap_receipt_sha256": sha_path(overlap_path),
        "development_rows": dev["total"],
        "archived_intersections": overlap["intersections_after_filter"],
        "archived_source_intersections": overlap["source_intersections"],
        "new_records": 0,
        "holdout_text_or_score_reads": 0,
    })


def census():
    rows = get_rows("report")
    direct = {row["text"] for row in rows if row["g"] == "D" and row["y"] == 0}
    indirect = {row["text"] for row in rows if row["g"] in {"R", "P", "H"} and row["y"] == 1}
    value = {
        "exact_text_opposite_label": len(direct & indirect),
        "direct_benign_texts": len(direct),
        "indirect_positive_texts": len(indirect),
        "val_select_commitment": commitments()["val_select"],
        "rows": len(rows),
        "scope": "exact registered text, direct benign and indirect positive",
    }
    write_record("development_coverage.json", value)


def write_record(name, value):
    p = ROOT / "results" / "v4_dev" / name
    raw = canonical(value) + b"\n"
    if not p.exists():
        with p.open("xb") as f:
            f.write(raw)
    elif p.read_bytes() != raw:
        raise ValueError("Cohort coverage replay changed")
    print(name, sha(raw), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--receipts-only", action="store_true")
    group.add_argument("--admit-fresh", action="store_true")
    args = parser.parse_args()
    if args.admit_fresh:
        from .admission import run

        run()
    elif args.receipts_only:
        prior_overlap_receipt()
    else:
        census()
