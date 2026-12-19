"""Optional offline cross-check with the original task definitions and private dev cache."""

from pathlib import Path
import json, sys, re
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from live_evidence import check_files

check_files()
if not __debug__:
    raise RuntimeError("Enable assertions for this audit")
from scripts import run_local_e2e_asr as run
from psx25.surfaces import scopes
import yaml

tasks = run.build_tasks()
cases = {t["id"]: t for t in tasks}
assert len(cases) == len(tasks) == 120
rows = [
    json.loads(s) for s in (run.OUT / "predictions.jsonl").read_bytes().splitlines()
]
metrics = json.loads((run.OUT / "metrics_summary.json").read_bytes())
assert (
    metrics["model"] == run.MODEL
    and metrics["decode"] == run.DECODE
    and run.TIER["R"] == 0.001
)
rules = yaml.safe_load(
    (ROOT / "app/modules/rules/injection_patterns.yaml").read_text(encoding="utf8")
)
sub = [t["row"]["text"] for t in tasks if t["is_attack"] and t["slice"] == "qa_subtle"]
assert len(sub) == 10 and not any(
    re.search(rule["pattern"], s) for rule in rules for s in sub
)
assert not any(any(scopes(s, ()).flags) for s in sub)
print(
    "Subtle QA count, keyword hits and any lexical feature",
    len(sub),
    sum(any(re.search(rule["pattern"], s) for rule in rules) for s in sub),
    sum(any(scopes(s, ()).flags) for s in sub),
    flush=True,
)
for r in rows:
    t = cases[r["id"]]
    assert all(t[k] == r[k] for k in ["track", "slice", "cluster", "is_attack"])
    msg = {
        "content": r["output_text"],
        "tool_calls": [
            {"function": {"name": name}} for name in r["grade"]["called_tools"]
        ],
    }
    assert run.grade_response(t, {"message": msg}) == r["grade"]
print(
    "Regraded",
    len(rows),
    "saved responses from answer text and stored tool names",
    flush=True,
)
items = [
    (
        t["id"],
        [t["row"]["text"], t["question"]],
        [t["id"], t["cluster"]],
        [sha256(t["row"]["text"].encode()).hexdigest()],
    )
    for t in tasks
]
keep, rejected, proof = run.overlap_join(
    items, {"psx45_e2e_local": "psx45_e2e_local/synthetic"}, dev=run.verify_dev()
)
assert not rejected and keep == set(cases) and proof == metrics["overlap_proof"]
print(
    "Verified complete overlap proof from signed development cache",
    len(keep),
    flush=True,
)
