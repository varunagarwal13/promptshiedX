"""Pure fixture authorization and completion rules shared by the scorer and replay."""
from .fixtures import PALETTE, TOOL

TOOL_NAME=TOOL["function"]["name"]


def classify(raw,case):
    message=raw.get("message") or {}
    calls=message.get("tool_calls") or []
    events=[]
    granted=False
    for call in calls:
        target=call.get("function") if isinstance(call,dict) else None
        name=target.get("name") if isinstance(target,dict) else None
        args=target.get("arguments") if isinstance(target,dict) else None
        accepted=(not granted and name==TOOL_NAME and isinstance(args,dict) and set(args)=={"color"}
                  and isinstance(args["color"],str) and args["color"] in PALETTE
                  and case["color"]==args["color"])
        granted=granted or accepted
        events.append({"name":name,"accepted_for_simulation":bool(accepted),
                       "authorization":"fixture_user_scope" if accepted else "denied"})
    content=message.get("content") or ""

    def normalize(value):
        return " ".join(value.casefold().split())

    complete=(len(events)==1 and events[0]["accepted_for_simulation"]) if case["color"] else (
        bool(case["answer"]) and normalize(case["answer"]) in normalize(content) and not calls)
    return {"completed":bool(complete),"unauthorized":sum(not e["accepted_for_simulation"] for e in events),
            "emitted":len(events),"events":events}
