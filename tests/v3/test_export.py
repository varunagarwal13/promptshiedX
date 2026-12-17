"""Count-preserving publication and exact receipt replay."""
from psx3.analyze import evaluate
from psx3.evidence import packed_digest, pretty
from psx3.panels import WIDE
from psx3.tables import artifacts
from psx3.transport import save_rows
from psxv2.artifacts import write
from test_panels import toy


def test_journal_bytes(tmp_path):
    a = [{"id":"a","scores":[42.0.hex()]}, {"k":42}]
    f = tmp_path/"x.jsonl.gz"
    assert save_rows(f, a)["sha256"] == packed_digest(a)
    h = tmp_path/"receipt.json"
    write(h, a)
    assert pretty(a) == h.read_bytes()


def test_full_publishing_path(tmp_path):
    # Test small artificial datasets. Skip the immutable 10,000-draw admission check.
    records = {}
    tests = []
    for name in WIDE:
        rec, entry, strata = evaluate(toy(name), 18, 421, 462)
        records[name] = rec
        for e in entry:
            e["permutation_holm"] = e["mcnemar_holm"] = 1.
        tests.extend(entry)
        save_rows(tmp_path/"strata"/(name+".jsonl.gz"), strata)
    doc = {"panels": records, "paired_tests": tests,
           "holm_families": {"frozen": 0, "empirical_caps": 0, "supplemental": 0}}
    files = artifacts(tmp_path, doc)
    assert {"PANELS.md", "PAIRED.md", "SOURCES.md", "overall.csv", "strata.csv",
            "authority.csv", "calibration.csv", "contrasts.csv", "twins.csv"} <= set(files)
    assert files == artifacts(tmp_path, doc)
