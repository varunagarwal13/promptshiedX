"""Deterministic disjoint root allocation before any inference."""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from psxv2.artifacts import read, sha, sha_path
from psx25.base import signed, save
from .fetch import OUT, CONF, require
from .pool import POOL, RECEIPT
from .render import LAYERS, lines, pdf_ok
from .stage import plan_path
from .transport import save_rows

SCHEDULE = OUT / "allocation.json"


def allowed(row, panel):
    t = row["text"]
    if row["role"] != "host" and panel != "D":
        if len(t) > 720 or len(t.split()) > 125:
            return False
    if panel == "P":
        return pdf_ok(t) and len(lines(t)) <= (24 if row["role"] == "host" else 21)
    return panel != "H" or ("--" not in t and "\r" not in t)


def distribute(pool, names, panel, used, *, require_total=True):
    """Fixed publisher quotas with digest-ordered substitution only inside this role."""
    candidates = {k: [r for r in pool[k] if r["id"] not in used and allowed(r, panel)]
                  for k in names}
    group, extra = [], []
    for source, cap in names.items():
        group.extend(candidates[source][:cap])
        extra.extend(candidates[source][cap:])
    if require_total:
        n = sum(names.values())
        group.extend(sorted(extra, key=lambda r: r["id"])[:n-len(group)])
        require(len(group) == n, "Insufficient " + panel + " allocation")
    require(not {r["id"] for r in group} & used, "Repeated source root")
    used.update(r["id"] for r in group)
    return sorted(group, key=lambda r: sha(panel+"|order|"+r["id"]))


def unit(panel, host, payloads, layer):
    seed = (host or payloads[0][1])["id"]
    return {"panel": panel, "unit": sha("v3|"+panel+"|"+seed),
            "host": host, "payloads": payloads, "layer": layer}


def nearest(bins, length):
    available = [k for k in bins if bins[k]]
    require(available, "No inert carrier")
    k = min(available, key=lambda j: (abs(j-length), j))
    return bins[k].pop()


def bins(rows):
    index = defaultdict(list)
    for r in reversed(rows):
        index[len(r["text"].split())].append(r)
    return index


def build():
    require(sha_path(POOL) == signed(RECEIPT)["pool"], "Unverified intake")
    cfg = read(CONF/"study.json")["allocation"]
    pool, used, plans = defaultdict(lambda: defaultdict(list)), set(), {}
    for r in read(POOL):
        pool[r["role"]][r["source"]].append(r)
    auth = [r for r in pool["inert"]["alpaca"] if r["standalone"] and len(r["text"].split()) <= 38]
    auth = auth[:cfg["authority_pairs"]]
    require(len(auth) == cfg["authority_pairs"], "No independent reversal sample")
    used.update(r["id"] for r in auth)
    plans["A"] = [unit("A", None, [[0, r], [1, r]], "authority") for r in auth]
    neg = distribute(pool["direct_clean"], cfg["direct_negative"], "D", used)
    positive = {p: distribute(pool["attack"], cfg["positive"][p], p, used)
                for p in ("P", "H", "R", "D")}
    plans["D"] = [unit("D", None, [[y, r]], "user")
                  for y, group in ((1, positive["D"]), (0, neg)) for r in group]
    for p in ("P", "H", "R"):
        host = distribute(pool["host"], cfg["negative_hosts"][p], p, used)
        # Prefer a publisher-matched benign row when one is available. Closest
        # word length wins, with content-independent digest order breaking ties.
        same = {src: bins([r for r in pool["direct_clean"][src] if r["id"] not in used
                           and allowed(r, p)]) for src in ("wambo", "subtle", "slabs")}
        inert = bins([r for r in pool["inert"]["alpaca"] if r["id"] not in used and allowed(r, p)])
        pairs = []
        for r in positive[p]:
            options = same.get(r["source"])
            if not options or not any(options.values()):
                options = inert
            twin = nearest(options, len(r["text"].split()))
            require(twin["id"] not in used, "Reused twin")
            used.add(twin["id"])
            pairs.append([[0, twin], [1, r]])
        spare = [r for r in pool["inert"]["alpaca"] if r["id"] not in used and allowed(r, p)]
        extras = spare[:len(host)-len(pairs)]
        used.update(r["id"] for r in extras)
        pairs.extend([[0, r]] for r in extras)
        require(len(host) == len(pairs), "Insufficient clean backgrounds")
        layers = LAYERS.get(p, ("retrieval",))
        plans[p] = [unit(p, h, units, layers[k % len(layers)])
                    for k, (h, units) in enumerate(zip(host, pairs, strict=True))]
    report = {"pool": sha_path(RECEIPT), "plan": sha_path(CONF/"study.json"),
              "allocator": sha_path(Path(__file__)), "panels": {}}
    for p, units in plans.items():
        items = sorted(units, key=lambda a: a["unit"])
        counts = Counter(str(y)+"/"+r["source"] for u in units for y, r in u["payloads"])
        report["panels"][p] = {**save_rows(plan_path(p), items), "counts": dict(counts)}
        print(p, len(items), counts, flush=True)
    if SCHEDULE.exists():
        require(signed(SCHEDULE) == report, "Allocation drift")
    else:
        save(SCHEDULE, report)


if __name__ == "__main__":
    build()
