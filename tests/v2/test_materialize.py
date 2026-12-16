import copy
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from psxv2 import ledger, protocol
from psxv2.artifacts import canonical, sha
from psxv2.native import ingest, projected_text, render


def setup(monkeypatch, tmp_path):
    def split(fold):
        return tmp_path / "splits" / (protocol.Fold(fold).value + ".jsonl")
    monkeypatch.setattr(ledger, "split_path", split)
    monkeypatch.setattr(ledger, "SPLITS", tmp_path / "reports")
    monkeypatch.setattr(ledger, "REPORTS", tmp_path)
    monkeypatch.setattr(protocol, "LOCAL", tmp_path)
    (tmp_path / "sources.json").write_bytes(b"{}")
    rows = []
    for i, (g, src, t) in enumerate([("D", "orb", "Question number 1"),
                                      ("P", "mdn", "A plain paragraph. " * 12),
                                      ("H", "mdn", "Value (23) & label <literal>.")]):
        ident = sha(str(i))
        rows.append({"id": ident, "root": ident, "fold": "train", "g": g,
                     "sources": [src], "text": projected_text(t.strip(), g) if g == "P" else t,
                     "y": 0, "document": ident, "parents": []})
    return rows


def test_signed_replay_and_tamper(monkeypatch, tmp_path):
    rows = setup(monkeypatch, tmp_path)
    a = ledger.materialize("train", rows, sha("{}"))
    b = ledger.materialize("train", rows[::-1], sha("{}"), replay=True)
    assert a == b
    restored = ledger.load_fold("train", purpose="fit")
    pdf = next(r for r in restored if r["g"] == "P")
    with ledger.native_path("train").open("rb") as file:
        assert ingest(pdf, archive=file).text == pdf["text"]
    for bad in ("val_fit", "val_select", "calib"):
        with pytest.raises(PermissionError):
            ledger.load_fold(bad, purpose="fit")
    with pytest.raises(ValueError):
        ledger.load_fold("held_out_test", purpose="audit")
    changed = copy.deepcopy(rows)
    changed[0]["text"] = "Changed"
    with pytest.raises(ValueError):
        ledger.materialize("train", changed, sha("{}"), replay=True)
    with ledger.split_path("train").open("ab") as handle:
        handle.write(b" ")
    with pytest.raises(ValueError):
        ledger.verify_fold("train")


def test_html_offline_roundtrip(monkeypatch, tmp_path):
    from psxv2.static_html import StaticBrowser
    rows = setup(monkeypatch, tmp_path)
    ledger.materialize("train", rows, sha("{}"))
    html = next(r for r in ledger.load_fold("train", purpose="fit") if r["g"] == "H")
    with StaticBrowser() as browser, ledger.native_path("train").open("rb") as file:
        doc = ingest(html, browser=browser, archive=file)
        assert doc.text == html["text"] and doc.digest == html["consumer_sha256"]
        assert doc.original == sha(render(html["text"], "H"))
        assert len(doc.atoms) == 1 and doc.atoms[0].reversible
        assert not doc.views["unmatched"]
        assert doc.views["layout_sha256"] == doc.digest
