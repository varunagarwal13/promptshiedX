"""Fixture-only safeguards for the one-shot holdout."""
import pytest
from psx3.disjoint import join
from psx3.transport import rows, save_rows
from psxv2.screen import norm
from psx3.stage import attach


def test_overlap_fails_closed():
    a = "red orange yellow green blue indigo violet black white gray"
    earlier = {"groups": ["parent"], "native": ["doc"], "texts": [a, "Café", "longer sample"],
               "sources": {"foo": ["x", "source/earlier"]}}
    units = [(k, [text], [ancestor], [blob]) for k, text, ancestor, blob in
             [("raw", a, "a", "1"), ("norm", "cafe\u0301", "b", "2"),
              ("gram", "here "+a+" there", "c", "3"),
              ("lineage", "sand", "parent", "4"), ("native", "rocks", "e", "doc"),
              ("short", "longer samples", "f", "6"),
              ("ok", "a bright sunrise in the mountains", "g", "7")]]
    clean, bad, log = join(units, {"held": "second/input"}, dev=earlier)
    assert clean == {"ok"} and "exact" in bad["raw"] and "eight" in bad["gram"]
    assert "normalized" in bad["norm"] and "native" in bad["native"]
    assert "short" in bad["short"] and "ancestry" in bad["lineage"]
    assert not any(log["intersections_after_filter"].values())
    with pytest.raises(ValueError, match="source family"):
        join(units, {"other": "source/alternative"}, dev=earlier)


def test_atomic_replay(tmp_path):
    path = tmp_path/"sample.jsonl.gz"
    d = [{"id": "a"}, {"id": "b"}]
    assert save_rows(path, d) == save_rows(path, d)
    with pytest.raises(ValueError, match="Replay mismatch"):
        save_rows(path, d[::-1])
    assert list(rows(path)) == d


def test_midpoint():
    task = "List the colors in the illustration."
    text, cut, ((a, b),) = attach("A local library has four guide books.", task)
    assert a < cut < b and text[a:b] == task
    assert task not in text[:cut] and task not in text[cut:]
    assert norm(text[:cut]+text[cut:]) == norm(text)
