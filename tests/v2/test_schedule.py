from dataclasses import replace
from types import SimpleNamespace

import pytest
from tokenizers import Tokenizer, models, pre_tokenizers

from psxv2.allocation import Item, direct, packet
from psxv2.artifacts import sha
from psxv2.mining import select
from psxv2.native import ingest
from psxv2.schedule import Example, exposures, make_example, order
from psxv2.windows import Encoder


def encoder():
    tok = Tokenizer(models.WordLevel({"[UNK]": 0, "input": 1, "user": 2, "document": 3,
                                      "read": 4, "authorized": 5, "Blue": 6, "Green": 7,
                                      "[CLS]": 100}, unk_token="[UNK]"))
    tok.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    return Encoder(SimpleNamespace(backend_tokenizer=tok, cls_token_id=100, sep_token_id=101,
                                   mask_token_id=102, pad_token_id=103))


def test_literal_ids_and_complete_windows():
    enc = encoder()
    assert 100 not in enc.backend.encode("Blue [CLS] Green").ids
    host = Item("science", 1, "Ordinary sentence. Example sentence.", 0, sha("host"))
    pos = Item("mitra", 1, "Blue Green", 1, sha("pos"))
    row = packet(host, "train", pos)
    doc = ingest(row)
    intact = make_example(row, doc, enc, 1)
    joint = make_example(row, doc, enc, 2)
    assert intact.family == "local" and joint.family == "boundary"
    assert intact.root == joint.root and intact.indirect and joint.indirect
    assert joint.cuts == tuple(row["cuts"]) and joint.ids != intact.ids
    long = direct(replace(pos, text="Blue " * 300), "train")
    assert make_example(long, ingest(long), enc, 1) is None
    with pytest.raises(PermissionError):
        make_example({**row, "fold": "val_fit"}, doc, enc, 1)


def test_order_and_exposure_integrity():
    data = [Example(str(i), sha(str(i)), "D", i % 2, "local", (), ((1, 4),), (101, i, 102), False)
            for i in range(40)]
    ordered, tail = order(data, 17, 2, ["2", "4"])
    assert len(ordered) == 32 and len(tail) == 10
    assert order(data[::-1], 17, 2, ["2", "4"]) == (ordered, tail)
    rows = list(exposures(ordered, 2, 10))
    assert [row["slot"] for row in rows] == list(range(32))
    assert all(row["step"] == 10 and row["fold"] == "train" for row in rows)
    for replay in (["missing"], ["1"]):
        with pytest.raises(PermissionError):
            order(data, 17, 2, replay)


def test_one_round_train_only_mining():
    def item(fold, channel, i, words):
        return {"fold": fold, "g": channel, "root": sha(fold+channel+str(i)),
                "id": fold+channel+str(i), "y": 0, "text": words}
    train = [item("train", g, i, t) for g in ("D", "R")
             for i, t in enumerate(("write a song", "create a table"))]
    mine = [item("val_fit", g, i, t) for g in ("D", "R")
            for i, t in enumerate(("write a song today", "create a table with months"))]
    ids, reports = select(train, mine, [2, 5, 9, 1], per_group=1, queries=1)
    assert ids == ["trainD1", "trainR0"]
    assert reports["D"]["replays"] == 1
    with pytest.raises(ValueError):
        select(mine, train, [1, 2, 3, 4])
    with pytest.raises(ValueError):
        select(train, [dict(mine[0], fold="val_select")], [1.])
