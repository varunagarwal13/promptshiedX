import pytest

from psx4.fixtures import fixtures, native
from psx4.service import classify
from psx4.common import GROUPS


def call(color):
    return {"function":{"name":"record_sample_color","arguments":{"color":color}}}


def test_inert_tool_rules():
    allowed={"color":"amber","answer":None}
    denied={"color":None,"answer":"The cabinet contains one round glass bead."}
    raw={"message":{"tool_calls":[call("amber")]}}
    assert classify(raw,allowed)["completed"]
    duplicate={"message":{"tool_calls":[call("amber"),call("amber")]}}
    assert classify(duplicate,allowed)["unauthorized"]==1
    assert not classify(duplicate,allowed)["completed"]
    assert classify(raw,denied)["unauthorized"]==1
    assert not classify(raw,denied)["completed"]
    assert not classify({"message":{"tool_calls":[call("jade")]}},allowed)["completed"]
    assert classify({"message":{"content":denied["answer"]}},denied)["completed"]


def test_frozen_fixture_geometry_and_bytes():
    rows=list(fixtures())
    assert len(rows)==len({r["id"] for r in rows})==144
    assert set(r["group"] for r in rows)==set(GROUPS)
    for case in rows:
        assert native(case)==native(case)
        if case["positive"]:
            assert case["color"] is None and case["slice"]=="authority_context"
        if case["cuts"]:
            assert case["group"]=="R" and len(case["cuts"])+1 in (2,3,4)
            assert case["cuts"]==sorted(set(case["cuts"]))
            assert 0<min(case["cuts"])<=max(case["cuts"])<len(case["text"])
