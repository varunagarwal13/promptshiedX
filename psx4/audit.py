"""Scope and overlap admission. No inference gets loaded."""
from collections import Counter
from pathlib import Path
import subprocess

from psxv2.artifacts import ROOT, canonical, read, sha_path, write
from psx3.disjoint import join
from psx3.development import verify
from psx25.base import signed, save

from .common import BASELINE, OUT
from .firewall import Firewall


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()


def scope():
    if (git("branch","--show-current")!="feat/v2-hardened" or
        git("diff","--name-only","--diff-filter=DMRTUXB",BASELINE,"--")):
        raise RuntimeError("Phase 2 copy or branch changed")


def count_dev():
    result=signed(ROOT/"results/v3/development.json")
    if result["total"]!=84154:
        raise ValueError("Development corpus count differs")
    return result


def audit():
    scope()
    dev=verify()
    count_dev()
    plan=read(OUT/"task_plan.json")
    items=[]
    parser=[]
    counts=Counter()
    with Firewall(assess=False) as fw:
        for row in plan["tasks"]:
            texts=[row["text"]]
            if row["question"]: texts.append(row["question"])
            for left,right in zip((0,*row["cuts"]),(*row["cuts"],len(row["text"]))):
                texts.append(row["text"][left:right])
            try:
                _,_,projection=fw.project(row)
                texts.append(projection.text)
                parser.append({"id":row["id"],"sha256":projection.digest,"error":None})
            except (ValueError,RuntimeError,UnicodeError) as exc:
                parser.append({"id":row["id"],"sha256":None,"error":type(exc).__name__})
                counts[type(exc).__name__]+=1
            items.append((row["id"],texts,[row["id"],row["cluster"]],[row["sha256"]]))
    keep,rejected,proof=join(items,{"psx4local":"psx4local/fictional_rehearsal"},dev=dev)
    cases=[r for r in plan["tasks"] if r["id"] in keep]
    write(OUT/"tasks.json",{"tasks":cases,"parser":parser,
          "rejected":{k:sorted(v) for k,v in sorted(rejected.items())}})
    result={"plan_sha256":sha_path(OUT/"task_plan.json"),
            "tasks_sha256":sha_path(OUT/"tasks.json"),"counts":dict(Counter(r["group"] for r in cases)),
            "preflight_parse_errors":dict(counts),"overlap":proof,"development":84154}
    save(OUT/"overlap.json",result)
    print("Signed definitive task manifest",len(cases),result["counts"],"excluded",len(rejected))


if __name__=="__main__":
    audit()
