import math

from ledger import num, pairs, save

from psx3 import backends as b
from psx3 import score
from psx25 import fusion as f
from psxv2.artifacts import canonical, sha

models = b.Models()
orig = b.predict
captured = []


def capture(view, g, maps, spec, key):
    if key == "fused":
        captured.append(view)
    return orig(view, g, maps, spec, key)


b.predict = capture
data = []
for group in ["FP", "FH"]:
    ref = {m["id"]: (m, p) for m, p in pairs(group)}
    for block in score.blocks(group):
        _, _, plans, refs, _ = score.decoded(block, models.modern.encoder)
        captured.clear()
        for (r, k), s, v, plan in zip(
            refs, models.views(plans), captured, plans, strict=True
        ):
            if k != "native":
                continue
            m, p = ref[r["id"]]
            frozen = p["views"][k]
            assert (
                frozen["evidence"] == sha(canonical(v))
                and s["scores"] == frozen["scores"]
            ), (s["evidence"], frozen["evidence"])
            x = f.coordinates(v, models.spec)
            model = models.maps["fused"]["indirect"]
            y = f.logit(model, x)
            assert y == num(s["scores"]["fused"])
            w = {i: z * model["weights"][i] for i, z in x.items()}
            thresh = num(models.cutoffs["fused"][s["g"]][0.005].hex_value)
            parts = {
                key: math.fsum(w[j] for j in names)
                for key, names in [
                    ("M", f.M),
                    ("P", f.P),
                    ("IR", f.IR),
                    ("lex", f.NAMES),
                    ("joint", f.JOINT),
                    ("union", ["union"]),
                ]
            }
            data.append(
                dict(
                    id=r["id"],
                    host=m["host"],
                    group=group,
                    score=y,
                    cutoff=thresh,
                    flag=y > thresh,
                    intercept=model["intercept"],
                    weights_times_x=w,
                    parts=parts,
                    raw=v,
                    opportunities=s["opportunities"],
                    tokens=s["tokens"],
                    keywords=num(p["standard"]["keywords"]),
                    native_rule_indices=[
                        i
                        for i, (rx, _) in enumerate(models.rules)
                        if rx.search(plan.doc.text)
                    ],
                    digest=s["evidence"],
                )
            )
        print(group, len(data), flush=True)
save("field.json", data)
