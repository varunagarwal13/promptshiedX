import json
from pathlib import Path

from ledger import num, save
from scipy.stats import beta

from psx25.base import get_rows, signed
from psxv2.artifacts import sha_path

t = signed(Path("reports/v25/thresholds.json"))
path = Path("v25_artifacts/scores/calib.jsonl")
assert t["scores"]["sha256"] == sha_path(path)
sets = {g: {k: [] for k in t["thresholds"]} for g in "DRPH"}
seen = set()
with path.open(encoding="utf8") as fp:
    for m, s in zip(get_rows("threshold"), map(json.loads, fp), strict=True):
        assert (
            m["root"] == s["root"]
            and m["root"] not in seen
            and s["g"] == m["g"]
            and m["fold"] == s["fold"] == "calib"
            and m["y"] == 0
            and not s["failure"]
        )
        seen.add(m["root"])
        for k, values in sets[s["g"]].items():
            values.append(max(num(v["scores"][k]) for v in s["views"]))
table = []
for g, methods in sets.items():
    for method, data in methods.items():
        data.sort(reverse=True)
        assert len(data) == 12000
        for a, old in t["thresholds"][method][g].items():
            for c in [120, 4, 2, 1] if method == "fused" else [120]:
                u = lambda k: float(beta.isf(0.05 / c, k + 1, len(data) - k))
                k = next(i - 1 for i in range(200) if u(i) > float(a))
                value = data[k]
                if c == 120:
                    assert k == old["k"] and value.hex() == old["hex_value"]
                if method == "fused":
                    table.append(
                        dict(
                            group=g,
                            alpha=a,
                            cells=c,
                            k=k,
                            above=sum(z > value for z in data),
                            upper=u(k),
                            hex=value.hex(),
                        )
                    )
verified = sum(len(c) for m in t["thresholds"].values() for c in m.values())
assert verified == 120
save("budget.json", dict(scores=t["scores"]["sha256"], verified=verified, rows=table))
