import collections
import json
import statistics
import sys

from ledger import num, out, save

source = "analytic" if "--analytic" in sys.argv else "field"
data = json.loads((out / (source + ".json")).read_bytes())
agg = {}
for g in ["FP", "FH", "both"]:
    pool = [d for d in data if g == "both" or d["group"] == g]
    sub = [d for d in pool if d["flag"]]
    pivot = lambda term: sum(v["score"] - term(v) <= v["cutoff"] for v in sub)
    a = {
        "n": len(pool),
        "flags": len(sub),
        "keyword": sum(d["keywords"] > 0 for d in sub),
        "hosts": dict(collections.Counter(d["host"] for d in sub)),
        "positive": {k: sum(v["parts"][k] > 0 for v in sub) for k in sub[0]["parts"]},
        "pivotal": {k: pivot(lambda v: v["parts"][k]) for k in sub[0]["parts"]},
        "individual": {
            k: pivot(lambda v: v["weights_times_x"][k])
            for k in sub[0]["weights_times_x"]
        },
        "tokens": [
            statistics.median(d["tokens"] for d in pool if d["flag"] == f)
            for f in (True, False)
        ],
        "windows": [
            statistics.median(
                d["opportunities"]["local"] for d in pool if d["flag"] == f
            )
            for f in (True, False)
        ],
        "local_over_first": sum(
            num(d["raw"]["scores"]["protectai_local_max"])
            > num(d["raw"]["scores"]["protectai_first512"])
            for d in sub
        ),
    }
    print(g, a)
    agg[g] = a
save("prelim.json" if source == "analytic" else "summary.json", agg)
