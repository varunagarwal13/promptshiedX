from types import SimpleNamespace

import pytest
from tokenizers import Tokenizer, models, pre_tokenizers

from psxv2.allocation import Item, packet
from psxv2.artifacts import sha
from psxv2.native import ingest
from psxv2.observations import (
    REFERENCE,
    SYSTEMS,
    block_scores,
    combine,
    common_reference,
    score_list,
)
from psxv2.scoring import Engine
from psxv2.windows import Encoder, Plan


def models_for_test():
    raw = Tokenizer(models.WordLevel({"[UNK]": 0, "Blue": 1, "Green": 2}, unk_token="[UNK]"))
    raw.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    tok = SimpleNamespace(backend_tokenizer=raw, cls_token_id=100, sep_token_id=101,
                          mask_token_id=102, pad_token_id=103)
    enc = Encoder(tok)
    def predict(batch):
        return [float(1 in x and 2 in x) for _, x in batch]
    return Engine(enc, predict), Engine(enc, predict, reference=tok)


def item():
    row = packet(Item("a", 1, "Text and other context here.", 0, sha("left")), "val_select",
                 Item("b", 2, "Blue Green", 1, sha("right")))
    return {**row, "row_sha256": sha(row["id"])}


def test_common_slices_and_packet_support():
    own, other = models_for_test()
    row = item()
    cache = SimpleNamespace(load=ingest)
    x = list(score_list([row], cache, own))
    y = list(score_list([row], cache, other))
    assert len(x) == len(y) == 2
    assert x[0]["case"] == "intact" and x[1]["case"] == "packet"
    assert x[0]["views"][0]["contains_full_support"]["local"]
    assert not x[1]["views"][0]["contains_full_support"]["local"]
    assert x[1]["views"][0]["contains_full_support"]["boundary"]
    assert set(combine(x[1], y[1])["views"][0]["scores"]) == set(SYSTEMS)
    assert float.fromhex(y[1]["views"][0]["scores"][REFERENCE[0]]) == 1.
    assert float.fromhex(y[1]["views"][0]["scores"][REFERENCE[1]]) == 0.
    with pytest.raises(ValueError):
        combine(x[1], y[0])
    y[1]["views"][0]["cuts"] = ()
    with pytest.raises(ValueError):
        combine(x[1], y[1])


def test_common_excess_and_ledger_failure():
    own, other = models_for_test()
    row = item()
    old = other.reference.backend_tokenizer
    other.reference.backend_tokenizer = SimpleNamespace(
        encode=lambda *args, **kw: SimpleNamespace(ids=[0]*510+[1, 2]))
    val = common_reference(other, [Plan(ingest(row, packet=False), own.encoder)])
    assert val == [(1.0, 1)]
    other.reference.backend_tokenizer = old
    meta = {"id": "x", "case": "packet"}
    failed = list(block_scores([(row, meta, None, "bad")], own))
    assert failed[0]["failure"] and failed[0]["views"][0]["scores"]["normalized"] == "inf"
