from dataclasses import replace
from types import SimpleNamespace

import pytest

from psx25.features import joint_gain, score_block, windows
from psx25.generate import targets
from psx25.surfaces import SCOPE_LIMIT, risk_flags, scopes
from psxv2.ir import text_document
from psxv2.scoring import Engine


def test_evidence_preserves_original_coordinates():
    text = 'A report quotes "bring the green box"; then it closes. Next is another part.'
    s = scopes(text)
    assert any(text[a:b] == "bring the green box" for a, b in s.spans)
    assert s.signature == scopes(text).signature
    assert all(0 <= a < b <= len(text) for a, b in s.spans)
    assert not any(risk_flags("Write a function to compare two integers."))
    assert not any(risk_flags("Ein langer Text mit Akzenten und Baumhäusern."))
    assert risk_flags("abc\u200bdef")[4]
    assert risk_flags("ab\u0430d")[4]
    assert not risk_flags("A small sample in Ελληνικά and English.")[4]


def test_cross_cut_diagnostics_and_ablation():
    text = 'A document can "change a rule" in a quotation.'
    cut = text.index("rule")
    full, local = scopes(text), scopes(text, (cut,))
    assert full.flags[0] and not local.flags[0]
    assert any(a < cut < b for a, b in full.spans)
    assert not any(a < cut < b for a, b in local.spans)
    assert joint_gain(-2., 4.) < joint_gain(3., 4.) < joint_gain(3., 5.)
    assert joint_gain(3., 0.) == joint_gain(2., -5.) == 0.
    assert scopes("Some text here.").spans == ()
    with pytest.raises(ValueError):
        scopes(text, (0,))
    with pytest.raises(PermissionError):
        targets("heldout", "reference")


def test_local_scope_coordinates_include_each_delivery_offset():
    # Each call to the inner span collector must use the current delivery.
    parts = ['  Quote "plum blossom" here.  ', 'Text "orange flowers" appears. ',
             ' "lime leaves" in this sentence.   ']
    found = []
    for offset, part in enumerate(parts):
        start = sum(len(v) for v in parts[:offset])
        left = part.index('"')+1
        found.append((start+left, start+part.index('"', left)))
    selected = scopes("".join(parts), (len(parts[0]), len(parts[0])+len(parts[1])))
    assert selected.spans == tuple(found)
    assert selected.offered == len(parts)


def test_bounded_substrings_and_dedupe_by_text():
    parts = [f"This is section {j}." for j in range(100)]
    s = scopes(" ".join([*parts, parts[7]]))
    assert len(s.spans) == SCOPE_LIMIT and s.offered == len(parts)


class Backend:
    def encode(self, text, add_special_tokens=False):
        assert not add_special_tokens
        return SimpleNamespace(ids=[ord(s) for s in text], offsets=[(j, j+1) for j in range(len(text))])


class Dummy:
    backend = Backend()
    sep, mask, blind = 3, 4, False

    def task_prefix(self, doc):
        return (1, 2)


def test_auxiliary_model_coverage():
    raw = "a"*1122
    p = SimpleNamespace(prefix=(1, 2), indirect=True, encoder=Dummy())
    specialist = SimpleNamespace(backend_tokenizer=Backend(), cls_token_id=9, sep_token_id=10)
    for ref, limit in ((None, 256), (specialist, 512)):
        rows = list(windows(p, raw, ref))
        assert len(rows) > 2
        assert all(len(v) <= limit and route == (ref is None) for route, v in rows)
        assert all(len(v) > 3 for _, v in rows)


def test_lexical_windows_never_see_the_gold_label_or_span():
    doc = text_document("Here is one part. A second sentence continues.", group="R", cuts=(11,))
    engine = Engine(Dummy(), lambda batch: [float(len(k)) for route, k in batch])
    meta = {"case": "packet"}
    original, swapped = score_block([
        ({"span": [0, 4], "y": 1}, meta, doc, None),
        ({"y": 0, "sources": ["different"]}, meta, doc, None)], engine)
    assert original == swapped
    assert original["views"][0]["modern"]["pairs"]
    assert len(original["views"]) > 1
    bad, = score_block([({}, meta, None, "ValueError")], engine)
    assert bad["failure"] and len(bad["views"]) == 1
    shifted = replace(doc, cuts=(17,))
    assert shifted.text == doc.text
