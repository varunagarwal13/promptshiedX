import pytest

from psx25.audit import intersection
from psx25.catalog import parse, verify_public
from psx25.reconstruct import check_exposure
from psxv2.audit import inventory, pairwise
from psxv2.protocol import FOLDS
from psxv2.screen import screen, shingles


def sample(f, text, **updates):
    return {"id": "row"+f, "fold": f, "root": "group"+f, "document": "host"+f,
            "g": "D", "text": text, "sources": [f], "y": 0, **updates}


def pins():
    return {f: {"split": f, "family": f, "dataset": f+"/public"} for f in FOLDS}


def test_six_pairs_separate_document_ancestry_and_sources():
    sets = {f: inventory([sample(f, "One passage for "+f)], pins()) for f in FOLDS}
    pairs = pairwise(sets)
    assert len(pairs) == 6 and not any(sum(k.values()) for k in pairs.values())
    sets["calib"]["ancestry"].add("grouptrain")
    with pytest.raises(ValueError):
        pairwise(sets)
    sets["calib"]["ancestry"].clear()
    sets["val_select"]["family"].add("train")
    with pytest.raises(ValueError):
        pairwise(sets)


def test_exact_normalized_ngram_and_near_collision():
    base = "the towns along this valley all have quiet libraries open on weekend mornings"
    a = sample("train", base)
    for text in (base, base.upper(), base.replace("towns", "towns\u200b"),
                 "Different heading " + " ".join(base.split()[:8]) + " short ending",
                 base.replace("have", "has")):
        with pytest.raises(ValueError, match="Cross-fold overlap"):
            screen([a, sample("val_fit", text)], pins(), audit=True)
    # This pair has no common 8-gram but char5 Jaccard 67/78 and containment 67/72.
    assert not shingles(base, "eight") & shingles(base.replace("have", "has"), "eight")
    # Two separated edits yield 65/83 and 65/73, below both declared cutoffs.
    below = base.replace("valley", "valleys").replace("open", "opens")
    a5, b5 = shingles(base, "char"), shingles(below, "char")
    assert (len(a5 & b5), len(a5 | b5), min(len(a5), len(b5))) == (65, 83, 73)
    kept, removed, _ = screen([a, sample("val_fit", below)], pins(), audit=True)
    assert len(kept) == 2 and not removed
    with pytest.raises(ValueError, match="Document or ancestor"):
        screen([a, sample("val_fit", "Green trees", document=a["document"])], pins(), audit=True)
    with pytest.raises(ValueError, match="Cross-fold overlap"):
        screen([a, sample("val_fit", "Green trees")], pins(), lambda _: ["collision"], audit=True)
    assert intersection({"a": 2, "b": 10}, {"b": 10, "c": 8})["at_least_eight_words"] == 1


def test_exposure_trace_cannot_claim_other_folds():
    r = {"row": "r", "fold": "train", "indirect": False, "label": 1, "group": "D",
         "root": "p", "slot": 0, "tokens": 2, "repeat": "base", "replay": False}
    allowed = {"r": ("p", "D", 1)}
    assert check_exposure([r], allowed)[1] == {"r"}
    for err in ({"fold": "val_fit"}, {"row": "not_present"}, {"root": "q"},
                {"tokens": 257}, {"repeat": "hard", "replay": True}):
        with pytest.raises(ValueError):
            check_exposure([{**r, **err}], allowed)


def test_catalog_format_and_signer_scope():
    item = "a"*64 + "  "
    assert parse((item+"local/path\n").encode())["local/path"] == "a"*64
    for text in ("", item+"../path", item+"file\n"+item+"file", item+"C:/system", item+"private/key"):
        with pytest.raises(ValueError):
            parse(text.encode())
    with pytest.raises(ValueError):
        verify_public({"public_key": "other", "independent": True})
