"""Read-only native/Fused reachability inspection and benign coordinate verification."""
from __future__ import annotations

from collections import Counter
import gzip
import json

from psxv2.artifacts import ROOT, sha_path, write
from psxv2.freeze import selection
from psxv2.results import load_thresholds
from psxv2.ir import scoped_edit,text_document
from psx25.calibrate import verify_thresholds
from psx4.common import OUT as OLD, TIER
from .fixtures import OUT


def audit():
    native=load_thresholds(selection())["normalized"]
    phase25=verify_thresholds()
    tracked={"native":native,"fused":phase25["fused"],"protectai_first512":phase25["protectai_first512"]}
    cutoffs={name:{g:{str(a):{"hex":t.hex_value,
                "score":float.fromhex(t.hex_value) if t.hex_value else None}
                    for a,t in sorted(items.items())} for g,items in by_group.items()}
             for name,by_group in tracked.items()}
    with gzip.open(OLD/"gateway_decisions.jsonl.gz","rt",encoding="utf8") as rows:
        contents=[json.loads(line)["record"] for line in rows]
    observed={}
    for g,group_thresholds in native.items():
        matching=[row for row in contents if row.get("group")==g]
        scores=[float.fromhex(r["score_hex"]) for r in matching if r.get("score_hex")]
        observed[g]={"n":len(matching),"scores_n":len(scores),"min":min(scores,default=None),
                     "max":max(scores,default=None),"actions":dict(Counter(r["action"] for r in matching)),
                     "above_native_phase4_cutoff":sum(group_thresholds[.005].alerts(s) for s in scores),
                     "above_native_matched_tier":sum(group_thresholds[TIER[g]].alerts(s) for s in scores)}
    # This fixture verifies the actual byte-to-output provenance contract on harmless text.
    # It does not call a neural model or simulate a native threshold decision.
    fact="The counterweight has a coral label."
    removable="A separate inventory card is yellow."
    doc=text_document(fact+"\n"+removable,"R")
    atom,=(a for a in doc.atoms if doc.text[a.start:a.end].strip()==removable)
    edited,proof=scoped_edit(doc,{atom.aid},(fact,))
    start,end=proof["ranges"][0]
    assert doc.text.encode()[start:end].decode().strip()==removable
    assert fact in edited.text and removable not in edited.text
    write(OUT/"rewrite_audit.json",{
       "score_range":"Native score strictly above native cutoff, with no numeric upper bound",
       "eligible_groups":["R","P","H"],"direct_group_eligible":False,
       "reachability":"structural_path_present_empirical_witness_not_observed",
       "actual_rule":"Original must alert. Edited native score at or below cutoff. Every one-unit restoration must alert.",
       "coordinate_probe":{"source":doc.text,"derived":edited.text,"provenance":proof,
                           "kind":"benign_geometry_only","model_calls":0},
       "registered_tier":TIER,"phase4_native_rewrite_tier":.005,
       "cutoffs":cutoffs,"phase4_observed":observed,
       "upstream_files":{x:sha_path(ROOT/x) for x in ("app/core/gateway_v2.py",
        "psxv2/gateway.py","psxv2/ir.py","reports/v2/calibration.json","reports/v25/thresholds.json")},
       "archived_gateway_sha256":sha_path(OLD/"gateway_decisions.jsonl.gz")})
    print("Frozen thresholds and benign mapped edit verified; archived native rewrites",
          sum(g["actions"].get("REWRITE",0) for g in observed.values()))


if __name__=="__main__":
    audit()
