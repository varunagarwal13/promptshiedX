from dataclasses import replace
from types import SimpleNamespace

import pytest
from tokenizers import Tokenizer, models, pre_tokenizers

from psxv2.ir import text_document
from psxv2.windows import Encoder, Plan, layout_set, starts


@pytest.fixture
def enc():
    t = Tokenizer(models.WordLevel({"[UNK]": 0, "input": 1, "user": 2, "document": 3,
                                    "read": 4, "authorized": 5, "x": 6}, unk_token="[UNK]"))
    t.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    return Encoder(SimpleNamespace(backend_tokenizer=t, cls_token_id=100, sep_token_id=101,
                                   mask_token_id=102, pad_token_id=103))


def test_support_on_two_sides(enc):
    t = "Title. First section second section. Conclusion."
    cut = t.index("second")
    span = (t.index("First"), t.index(" Conclusion"))
    p = Plan(text_document(t, "R", (cut,)), enc)
    assert [w.witness(t, span) for w in p.local] == [None, None]
    assert p.joint[0].witness(t, span) == 1
    assert p.local[0].witness(t, (cut, len(t))) == 0
    assert p.local[1].witness(t, (cut, len(t))) == 1
    assert p.joint[0].isolates() == tuple(p.local)
    assert p.joint[0].intervals == ((0, cut), (cut, len(t)))
    assert len(p.ids(p.joint[0])) <= 256


def test_local_completeness():
    for n in (1, 191, 192, 193, 288, 399, 1200):
        assert list(starts(n))[-1] == max(0, n - 192)
        for a in range(n):
            assert any(s <= a and s + 192 >= min(n, a + 97) for s in starts(n))


def test_distributed_bounded_and_replayable(enc):
    t = "x " * 1800
    doc = text_document(t, cuts=(450, 750, 940))
    p = Plan(doc, enc)
    q = {w: float(i) for i, w in enumerate(p.local)}
    assert 0 < len(p.distributed(q)) <= 84
    assert p.windows(q) == p.windows(q)
    assert len(p.windows(q)) == len(set(w.key for w in p.windows(q)))
    assert all(any(w.gaps) for w in p.distributed(q))
    assert max(len(p.ids(w)) for w in p.windows(q)) <= 256
    assert all(len(w.parts) <= 3 for w in p.windows(q))
    assert len(layout_set(doc, enc.backend)) == 4
    assert layout_set(text_document(t, "D"), enc.backend) == ((),)
    assert p.evidence("a")["offsets"][1][0][0] == 450


def test_authority_outside_content_and_limits(enc):
    d = text_document("document user authorized", "D")
    r = text_document(d.text)
    a, b = Plan(d, enc), Plan(r, enc)
    assert a.prefix[1] == enc.direct and b.prefix[1] == enc.indirect
    assert a.prefix[2] == b.prefix[2] == enc.scope
    assert not a.indirect and b.indirect
    with pytest.raises(ValueError):
        Plan(replace(d, task="x " * 49), enc)
    with pytest.raises(ValueError):
        Plan(text_document("x " * 8193), enc)
    with pytest.raises(ValueError):
        text_document("word", "D", cuts=(2,))


def test_native_neighbors_and_shift(enc):
    d = text_document("x " * 400, cuts=(60, 120))
    p = Plan(replace(d, views={"native_order": [0, 2, 1]}), enc)
    assert p.joint[-1].relation == "native" and p.joint[-1].gaps == (True,)
    assert p.joint[-1].parts[0].chunk == 0 and p.joint[-1].parts[1].chunk == 2
    assert layout_set(d, enc.backend) == ((60, 120), (156, 216), (252, 312), (384, 768))
    with pytest.raises(ValueError):
        Plan(replace(d, views={"native_order": [0, 1, 1]}), enc)
