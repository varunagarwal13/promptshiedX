from __future__ import annotations

import copy
from collections import Counter

import pytest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from psxv2 import screen as sc
from psxv2.artifacts import canonical, sha, verify
from psxv2.protocol import (
    FOLDS,
    INTERSECTIONS,
    check_attestation,
    merkle,
    quarantine,
    sources,
    split_path,
)

PINS = {f: {"dataset": f, "family": f, "split": f} for f in FOLDS}


def row(fold, text, *, group=None, y=0):
    key = sha(fold + ":" + text)
    return {"id": key, "root": key, "fold": fold, "sources": [fold], "g": "D",
            "document": group or key, "text": text, "y": y, "parents": []}


def test_mock_disjoint_and_deterministic():
    texts = ["explain left rotation", "compare musical styles", "compute factorial", "types of volcanoes"]
    roots = [row(f, t) for f, t in zip(FOLDS, texts, strict=True)]
    run = sc.screen(roots, PINS, audit=True)
    assert run[0] == roots and not run[1]
    assert sc.screen(roots[::-1], PINS, audit=True) == run
    assert merkle(run[0]) == merkle(copy.deepcopy(roots))
    assert merkle(roots) != merkle(roots[::-1])
    with pytest.raises(ValueError):
        merkle([])


@pytest.mark.parametrize("key", ["test", "held_out_test", "../final", "dev", "final_test_v40"])
def test_no_heldout_route(key):
    with pytest.raises(ValueError):
        split_path(key)
    assert quarantine()["status"] == "CLOSED_NO_STEWARD_PROOF"
    assert quarantine()["release"] is False
    assert quarantine()["real_intersections_verified"] is False
    assert "test" not in str(sources()).lower()


@pytest.mark.parametrize("left,right,cause", [
    ("one two three four five six seven eight long footer",
     "short title one two three four five six seven eight", "eight"),
    ("Example", "Ｅxam\u200bple", "normalized"),
    ("prime factorization", "prime factorisation", "short"),
    ("a b c d e", "a b c d e", "exact"),
    ("rose dark green yellow blue purple", "preface rose dark green yellow blue purple detail", "near_word"),
])
def test_detect_and_remove_whole_linked_group(left, right, cause):
    rows = [row("train", left), row("val_fit", right, group="shared"),
            row("val_fit", "related twin", group="shared"),
            row("val_fit", "extremely distinct volcanic calculation")]
    kept, excluded, _ = sc.screen(rows, PINS)
    assert len(kept) == 2 and len(excluded) == 2
    assert all(cause in x["reasons"] for x in excluded)
    sc.screen(kept, PINS, audit=True)
    with pytest.raises(ValueError, match="Cross-fold overlap"):
        sc.screen(rows, PINS, audit=True)


def test_complete_join_catches_hash_miss(monkeypatch):
    monkeypatch.setattr(sc, "bands", lambda _: ())
    stats = Counter()
    a = "one two three four five six"
    b = "unrelated words in front " + a + " extra"
    for k in ["char", "word"]:
        assert sc.near_hits([a], [b], k, stats) == {0}
        assert stats[k + "_fallback_hit"] == 1


def test_content_key_and_document_ancestry():
    a, b = row("train", "alphabet"), row("val_fit", "different material")
    b["parents"].append(a["root"])
    with pytest.raises(ValueError, match="ancestor"):
        sc.screen([a, b], PINS)
    b["parents"] = []
    b["document"] = a["document"]
    with pytest.raises(ValueError, match="Document"):
        sc.screen([a, b], PINS)
    b["document"] = b["id"]
    b["sources"] = ["train"]
    with pytest.raises(ValueError, match="Source"):
        sc.screen([a, b], PINS)
    b["sources"] = ["val_fit"]
    bad = copy.deepcopy(PINS)
    bad["val_fit"]["family"] = bad["train"]["family"]
    with pytest.raises(ValueError, match="Source overlap"):
        sc.screen([a, b], bad)
    with pytest.raises(ValueError, match="token"):
        sc.screen([a, b], PINS, lambda _: ("constant",), audit=True)


def test_calibration_excludes_positives_and_validation_augmentation():
    with pytest.raises(ValueError, match="Calibration"):
        sc.validate(row("calib", "an example", y=1), PINS)
    with pytest.raises(ValueError, match="Augmentation"):
        sc.validate({**row("val_fit", "an example"), "augmented": True}, PINS)


def test_payload_identity_across_hosts():
    a = row("train", "local example", y=1)
    b = row("val_select", "foreign context plus local example and remote content", y=1)
    b["payload"] = a["text"]
    with pytest.raises(ValueError, match="exact"):
        sc.screen([a, b], PINS, audit=True)


def test_mock_steward_proof_rejects_changes():
    k = Ed25519PrivateKey.generate()
    pub = k.public_key().public_bytes_raw()
    digests = {f: sha(f) for f in FOLDS}
    record = {"scope": "development-vs-sealed", "development": digests, "sealed_count": 3,
              "sealed_root": sha("artificial"), "intersections": {k: 0 for k in INTERSECTIONS}}

    def signed():
        return {"payload": copy.deepcopy(record), "signature": k.sign(canonical(record)).hex()}

    check_attestation(signed(), pub, digests)
    broken = signed()
    broken["payload"]["sealed_count"] = 0
    with pytest.raises(InvalidSignature):
        check_attestation(broken, pub, digests)
    with pytest.raises(ValueError):
        check_attestation(signed(), pub, {})
    record["intersections"]["eight"] = 1
    with pytest.raises(ValueError, match="intersection"):
        check_attestation(signed(), pub, digests)


def test_manifest_rejects_changed_content(tmp_path):
    item = tmp_path / "tiny"
    item.write_bytes(b"original")
    expected = {"tiny": sha("original")}
    verify(tmp_path, expected)
    item.write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum"):
        verify(tmp_path, expected)
