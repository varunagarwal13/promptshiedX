"""Descriptive Phase 2 score audit. No fitting or threshold search."""
from collections import Counter
from datetime import datetime, timezone
from statistics import median

from psxv2.artifacts import LOCAL, REPORTS, ROOT, read, sha_path, write
from psxv2.ledger import load_fold, jsonlines
from psxv2.protocol import verify_local, sign_local

OUT = ROOT / "reports" / "v25" / "tail.json"


def inputs():
    base = REPORTS / "runs" / "modern"
    prior = verify_local(read(REPORTS / "validation.json"))
    if prior["alias"] != "modern" or prior["assessment_role"] != "val_select":
        raise ValueError("Wrong validation panel")
    threshold = float.fromhex(prior["gates"]["direct"]["observed"]["threshold_hex"])
    rows = {r["id"]: r for r in load_fold("val_select", purpose="validation")}
    dest = LOCAL / "runs" / "modern" / "validation_routed.jsonl"
    record = verify_local(read(base / "validation_routed.json"))
    if sha_path(dest) != record["ledger"]["sha256"]:
        raise ValueError("Stale score ledger")
    clean, attacks = [], []
    for e in jsonlines(dest):
        r = rows[e["id"]]
        if r["row_sha256"] != e["manifest_row"] or e["fold"] != "val_select":
            raise ValueError("Observation identity changed")
        view = e["views"][0]
        score = float.fromhex(view["scores"]["normalized"])
        if r["g"] == "R" and e["case"] == "intact" and not r["y"] and r["role"] == "passage":
            clean.append((score, r, view))
        if r["g"] == "D" and r["y"]:
            attacks.append((score, r, view))
    sort = lambda x: (-x[0], x[1]["id"])
    clean.sort(key=sort)
    attacks.sort(key=sort)
    missed = [item for item in attacks if item[0] <= threshold]
    if (len(clean), len(attacks), len(missed)) != (6000, 836, 447):
        raise ValueError("Panel count mismatch")
    return threshold, {"benign_intact": clean[:20], "miss_nearest": missed[:20],
                       "miss_lowest": missed[-20:][::-1]}, attacks


def run():
    from psxv2.inference import configure, engine_for
    from psxv2.native import ingest

    if OUT.exists():
        raise PermissionError("Audit already recorded")
    configure()
    t, groups, attacks = inputs()
    engine = engine_for("modern")
    audit = {}
    for label, samples in groups.items():
        docs = [ingest(row, packet=False) for _, row, _ in samples]
        entries = []
        for (s, r, v), (scan,) in zip(samples, engine.views(docs), strict=True):
            if scan.scores()["normalized"].hex() != s.hex():
                raise RuntimeError("Replay mismatch")
            best = max(scan.opportunities, key=lambda o: o.u)
            entries.append({"id": r["id"], "root": r["root"], "source": r["sources"],
                            "style": r["provenance"][-1]["style"], "score": s,
                            "highest_window_logit": best.signal.h, "window_evidence": best.u,
                            "count": len(scan.opportunities), "tokens": v["tokens"],
                            "clipped_windows": sum(abs(o.u) == 12 for o in scan.opportunities)})
        audit[label] = {"entries": entries, "median_score": median(e["score"] for e in entries),
                        "styles": dict(Counter(e["style"] or "n/a" for e in entries)),
                        "clipped": sum(e["clipped_windows"] for e in entries)}
    tr = verify_local(read(REPORTS / "runs" / "modern" / "training.json"))
    use = Counter()
    for epoch in tr["epochs"]:
        use.update(epoch["by_route"])
    result = {"time_utc": datetime.now(timezone.utc).isoformat(), "stage": "before_fit",
              "source": sha_path(REPORTS / "validation.json"), "direct_cut": t,
              "exposures": dict(use), "direct_misses": 447,
              "direct_positive_below_zero": sum(s < 0 for s, _, _ in attacks),
              "direct_misses_above_zero": sum(0 < s <= t for s, _, _ in attacks),
              "groups": audit, "used_as_fitting_examples": False, "release": False}
    print("audit", write(OUT, sign_local(result)), "clipped", {n: g["clipped"] for n, g in audit.items()})


if __name__ == "__main__":
    run()
