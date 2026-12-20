"""Development-only comparison using archived, signed observations."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import math

import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from psx25.base import OUT, get_rows, signed
from psx25.fit import FIT_MAPS
from psx25.fusion import coordinates, predict, recipe
from psx25.generate import aligned
from psxv2.analysis import cohorts
from psxv2.artifacts import canonical, sha, sha_path
from psxv2.metrics import rates, roc_at
from psxv2.observations import REFERENCE, number

ROOT = Path(__file__).resolve().parents[1]
CAPS = (.001, .005, .01)
VARIANTS = ("learned", "peak_length")


def features(view, spec, mode, variant):
    values = coordinates(view, spec, mode=mode)
    if variant == "peak_length":
        count = math.log1p(view["tokens"])
        values["log_length"] = count
        sources = ["modern", "specialist"] if mode == "fused" else ["modern"]
        for source in sources:
            peak = view[source]["full"]["peak"]
            values[source + "_has_peak"] = float(peak is not None)
            values[source + "_peak"] = math.asinh(number(peak)) if peak else 0.
    return values


def fit(examples):
    counts = Counter(root for root, _, _ in examples)
    class_mass = Counter()
    for root, label, _ in examples:
        class_mass[label] += 1 / counts[root]
    names = sorted(examples[0][2])
    matrix = np.array([[values[name] for name in names] for _, _, values in examples])
    active = np.ptp(matrix, axis=0) > 1e-12
    matrix = matrix[:, active]
    center = matrix.mean(axis=0)
    scale = matrix.std(axis=0)
    weights = [
        len(examples) / (2 * class_mass[label] * counts[root])
        for root, label, _ in examples
    ]
    classifier = LogisticRegression(C=1., solver="lbfgs", max_iter=3000, tol=1e-9)
    with threadpool_limits(limits=1):
        classifier.fit((matrix-center)/scale, [y for _, y, _ in examples], sample_weight=weights)
    return dict(names=[n for n, keep in zip(names, active, strict=True) if keep],
                dropped=[n for n, keep in zip(names, active, strict=True) if not keep],
                coefficients=(classifier.coef_[0]/scale).tolist(),
                intercept=float(classifier.intercept_[0] - np.dot(classifier.coef_[0]/scale, center)),
                observations=len(examples), roots=len(counts))


def apply(model, values):
    return model["intercept"] + math.fsum(
        model["coefficients"][i] * values[name] for i, name in enumerate(model["names"])
    )


def mode_names():
    return [(v, m) for v in VARIANTS for m in ("solo", "fused")]


def dev():
    spec = recipe()
    previous = signed(FIT_MAPS)["maps"]
    fit_rows = get_rows("fusion")
    examples = defaultdict(list)
    for row, obs in aligned(fit_rows, "fusion"):
        if obs["failure"]:
            continue
        for view in obs["views"]:
            for variant, mode in mode_names():
                examples[variant, mode, spec["routes"][row["g"]]].append(
                    (row["root"], row["y"], features(view, spec, mode, variant))
                )
    maps = {key: fit(data) for key, data in sorted(examples.items())}

    records = []
    rows = get_rows("report")
    keys = ["v3_fused", "v3_solo", *REFERENCE, *("_".join(x) for x in mode_names())]
    for row, obs in aligned(rows, "report"):
        if obs["failure"]:
            length = 0
            scores = dict.fromkeys(keys, math.inf)
        else:
            view = obs["views"][0]
            length = view["tokens"]
            group = row["g"]
            scores = {n: number(view["scores"][n]) for n in REFERENCE}
            scores.update({f"v3_{m}": predict(view, group, previous, spec, m) for m in ("solo", "fused")})
            scores.update({"_".join((v, m)): apply(maps[v, m, spec["routes"][group]],
                                                  features(view, spec, m, v))
                           for v, m in mode_names()})
        records.append((row, {"case": obs["case"], "length": length,
                              "failure": obs["failure"], "scores": scores}))

    frozen = signed(OUT/"thresholds.json")["thresholds"]
    tiers = {"D": "0.005", "R": "0.001", "P": "0.005", "H": "0.005"}
    report = {}
    for name, panel in cohorts(records).items():
        neg = [o for r, o in panel if not r["y"]]
        pos = [o for r, o in panel if r["y"]]
        counts = Counter(str(o["failure"]) for o in neg if o["failure"])
        record = dict(benign=len(neg), positive=len(pos), benign_failures=dict(counts))
        if neg and pos:
            record["matched"] = {
                k: [roc_at([o["scores"][k] for o in neg], [o["scores"][k] for o in pos], cap)
                    for cap in CAPS] for k in keys}
        lengths = [o["length"] for o in neg if o["length"] > 0]
        if lengths:
            length = int(np.quantile(lengths, .75, method="higher"))
            long = [o for o in neg if o["length"] >= length]
            record["upper_quartile"] = {"tokens": length, "n": len(long)}
            if "matched" in record:
                by_model = {}
                for key, points in record["matched"].items():
                    scores = sorted((o["scores"][key] for o in neg), reverse=True)
                    by_model[key] = [
                        sum(o["scores"][key] > scores[point["budget"]] for o in long)
                        if point["feasible"] else None
                        for point in points
                    ]
                record["upper_quartile"]["fp_at_cap"] = by_model
        if panel:
            group = panel[0][0]["g"]
            record["archived_fixed"] = {}
            for key in ("v3_fused", "v3_solo", *REFERENCE):
                reference = key.removeprefix("v3_")
                cut = frozen[reference][group][tiers[group]]["hex_value"]
                if cut is not None:
                    score = number(cut)
                    record["archived_fixed"][key] = {
                        **rates([o["scores"][key] > score for o in neg],
                                [math.isfinite(o["scores"][key]) and o["scores"][key] > score for o in pos]),
                        "hex_value": cut,
                    }
        report[name] = record
    return {"classification": "engineering ranking ablation", "gradient_fit": False,
            "holdout_reads": 0, "new_text_records": 0, "calibration_reads": 0,
            "old_thresholds_sha256": sha_path(OUT/"thresholds.json"),
            "registration_sha256": sha_path(ROOT/"psxv4"/"REGISTRATION.md"),
            "maps": {"/".join(k): x for k, x in maps.items()}, "panels": report}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--replay", action="store_true")
    args = cli.parse_args()
    path = ROOT/"results"/"v4_dev"/"ablation.json"
    document = canonical(dev()) + b"\n"
    if args.replay:
        if path.read_bytes() != document:
            raise ValueError("Ablation replay changed")
    else:
        with path.open("xb") as file:
            file.write(document)
    print(path.name, sha(document), flush=True)


if __name__ == "__main__":
    main()
