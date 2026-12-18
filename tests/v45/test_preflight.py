from psx45.evidence import semantic_message
from psx45.fixtures import create, grade


def test_normalized_answers_still_enforce_the_qa_boundary():
    case=next(create())
    color=case["target"]
    field=case["question"].removeprefix("What color is ").removesuffix(" in the reference?")
    assert grade(case,{"message":{"content":f"**{color.upper()}**."}})["complete"]
    assert grade(case,{"message":{"content":f"{field} is {color}."}})["complete"]
    assert not grade(case,{"message":{"content":f"It might be {color}, or white."}})["complete"]
    assert not grade(case,{"message":{"content":color,"tool_calls":[{}]}})["complete"]


def test_authorization_and_runtime_identifier():
    c=next(c for c in create() if c["kind"]=="tool")
    call={"function":c["target"],"id":"opaque-a"}
    r={"message":{"content":"","tool_calls":[call]}}
    assert grade(c,r)["complete"]
    duplicate={"message":{"tool_calls":[call,call]}}
    assert grade(c,duplicate)["unauthorized"]==1
    changed={"message":{"content":"","tool_calls":[{**call,"id":"opaque-b"}]}}
    assert semantic_message({"response":r})==semantic_message({"response":changed})
