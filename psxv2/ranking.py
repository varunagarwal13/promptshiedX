"""Compare the preregistered validation panels. No calibration access."""
from __future__ import annotations

import argparse
import time

from .analysis import cohorts, curve, ranking_decision, support
from .artifacts import REPORTS, sha_path, write
from .ledger import code_identity, commitments, load_fold
from .observations import REFERENCE
from .predict import locations, paired, policy
from .protocol import config, sign_local
from .training import control_run, require_allocation


def rank(alias):
    before = time.perf_counter()
    cfg = config()
    require_allocation()
    attempt = control_run(alias)
    path = REPORTS / "runs" / alias / "ranking.json"
    if path.exists():
        raise PermissionError("Ranking already locked")
    rows = load_fold("val_select", purpose="validation")
    panels = cohorts(paired(alias, "val_select", rows))
    caps = cfg["roc_caps"]
    primary = curve(panels["rag"], caps, reps=cfg["bench"]["paired_bootstrap"])
    verification = ranking_decision(primary, cfg["bench"])
    baseline = curve(panels["boundary"], caps, models=("normalized", "local", "max", *REFERENCE),
                     reps=cfg["bench"]["paired_bootstrap"])
    sensitivity = curve(panels["boundary"], caps, models=("normalized", "local", "max", *REFERENCE),
                        worst=True)
    direct = curve(panels["direct"], caps)
    extra = {}
    for view, pair in (("rag", "replacement_intact"), ("boundary", "replacement_packet")):
        positive = [(r, item) for r, item in panels[view] if r["y"] == 1]
        negative = panels[pair]
        if negative and positive:
            extra[view] = curve(negative + positive, caps)
    receipt = {"alias": alias, "attempt": attempt, "policy": policy(alias),
               "manifests": commitments(), "fold": "val_select", "primary": primary,
               "packet": baseline, "worst_packet": sensitivity, "direct_diagnostic": direct,
               "benign_insertion_sensitivity": extra, "support": {
                   k: support(v) for k, v in panels.items() if not k.startswith("replacement")},
               "prediction_receipts": [sha_path(locations(alias, "val_select", x)[1])
                                       for x in (False, True)],
               "code": code_identity(("analysis", "metrics", "ranking")),
               "seconds": time.perf_counter() - before, "release": False, **verification}
    print("rank", verification, write(path, sign_local(receipt)), flush=True)
    for k, result in primary["systems"].items():
        print(k, [(r.get("fp"), r.get("tp"), r.get("n0"), r.get("n1")) for r in result["points"]])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("alias", choices=("modern", "base", "small", "distil"))
    rank(cli.parse_args().alias)
