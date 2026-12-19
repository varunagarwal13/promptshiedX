import collections
import json

from ledger import num, out, pairs, save

table = json.loads((out / "budget.json").read_text())["rows"]
for g in "DRPH":
    for name in ["intact", "split"] if g == "R" else ["native"]:
        a = list(pairs(g))
        print(g, name, len(a), a[0][1]["views"].keys())
        for line in table:
            if line["group"] != g:
                continue
            z = collections.Counter()
            for m, p in a:
                v = p["views"][name]
                y = m["y"]
                z["n" + str(y)] += 1
                if "failure" in v:
                    z["fail" + str(y)] += 1
                elif num(v["scores"]["fused"]) > num(line["hex"]):
                    z["alert" + str(y)] += 1
            line[name] = dict(z)
            if g in "DR":
                print(
                    line["alpha"],
                    line["cells"],
                    line["k"],
                    round(num(line["hex"]), 5),
                    z["alert0"],
                    z["alert1"],
                )
save("impact.json", table)
