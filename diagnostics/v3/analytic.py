import json
import math
from types import SimpleNamespace

from ledger import num, pairs, rows, save

from psx3.transport import unpack
from psx25.surfaces import NAMES, scopes
from psxv2.stack import structure

model = json.load(open("reports/v25/meta.json"))["payload"]["maps"]
th = json.load(open("reports/v25/thresholds.json"))["payload"]["thresholds"]["fused"]
data = []
for g in ["FP", "FH"]:
    for (m, p), q in zip(
        pairs(g), rows(f"v3_artifacts/inputs/{g}.jsonl.gz"), strict=True
    ):
        assert m["id"] == q["id"]
        v = p["views"]["native"]
        doc = unpack(q["docs"]["native"])
        s = structure(doc, SimpleNamespace(intervals=[(0, len(doc.text))]))
        assert not v["cuts"]
        sc = v["scores"]
        x = dict(zip(NAMES, scopes(doc.text, ()).flags))
        x.update(
            hidden=max(s[j] for j in (0, 5, 7)),
            discrepancy=max(s[j] for j in (1, 2, 3, 4, 6, 9, 11)),
            gain=0.0,
            signed_delta=0.0,
            m_main=math.asinh(num(v["m_raw"]) / 2),
            p_native=math.asinh(num(sc["protectai_first512"]) / 4),
            p_local=math.asinh(num(sc["protectai_local_max"]) / 4),
        )

        def solve(name, feature):
            a = model[name]["indirect"]
            w = a["weights"]
            x[feature] = (
                num(sc[name])
                - a["intercept"]
                - math.fsum(w[k] * x[k] for k in w if k != feature)
            ) / w[feature]

        solve("solo_core", "m_order")
        solve("solo", "m_scope")
        solve("specialist_routed", "p_scope")
        x["union"] = max(x["m_scope"], x["p_scope"])
        a = model["fused"]["indirect"]
        w = {k: x[k] * z for k, z in a["weights"].items()}
        score = a["intercept"] + math.fsum(w.values())
        y = num(sc["fused"])
        assert abs(score - y) < 1e-10, (m["id"], score, y)
        threshold = num(th[g[-1]]["0.005"]["hex_value"])
        parts = {
            key: math.fsum(w[j] for j in names)
            for key, names in [
                ("M", ["m_main", "m_order", "m_scope"]),
                ("P", ["p_native", "p_local", "p_scope"]),
                ("IR", ["hidden", "discrepancy"]),
                ("lex", NAMES),
                ("joint", ["gain", "signed_delta"]),
                ("union", ["union"]),
            ]
        }
        data.append(
            dict(
                id=m["id"],
                group=g,
                host=m["host"],
                score=y,
                cutoff=threshold,
                flag=y > threshold,
                weights_times_x=w,
                parts=parts,
                raw=v,
                opportunities=v["opportunities"],
                tokens=v["tokens"],
                keywords=num(p["standard"]["keywords"]),
            )
        )
save("analytic.json", data)
