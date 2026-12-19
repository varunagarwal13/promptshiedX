"""Offline integrity checks. Run from the repository root without downloaded source corpora."""

import gzip
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

base = Path(__file__).parent


def load(stem):
    return json.loads((base / (stem + ".json")).read_bytes())


def require(value, description):
    if not value:
        raise ValueError(description)


def main():
    for folder in [Path("paper"), base]:
        for row in (folder / "SHA256SUMS").read_text().splitlines():
            digest, path = row.split("  ", 1)
            raw = Path(path).read_bytes()
            if path == "HOSTILE_LOOPHOLE_AUDIT.md":
                raw = raw.replace(b"\r\n", b"\n")
            require(hashlib.sha256(raw).hexdigest() == digest, path)
    for path, h in load("signed").items():
        require(hashlib.sha256(Path(path).read_bytes()).hexdigest() == h, path)
    print(len(load("signed")), "signed report hashes match")
    budget = load("budget")
    thresholds = json.loads(Path("reports/v25/thresholds.json").read_bytes())["payload"]
    require(
        thresholds["scores"]["sha256"] == budget["scores"], "wrong calibration scores"
    )
    require(len(budget["rows"]) == 48, "incomplete operating grid")
    for a, b in zip(budget["rows"], load("impact"), strict=True):
        require(all(b[k] == v for k, v in a.items()), "calibration and impact drift")
        if a["cells"] == 120:
            prev = thresholds["thresholds"]["fused"][a["group"]][a["alpha"]]
            require(
                a["hex"] == prev["hex_value"] and a["k"] == prev["k"],
                "frozen cutoff mismatch",
            )
    print("48 scenarios, frozen Fused cutoffs identical")
    archive = load("archive")
    failed = load("structures")
    require(
        len(archive) == 67
        and {x["id"] for x in archive} == {x["id"] for x in failed if not x["y"]},
        "archived coverage",
    )
    require(all(x["base"] == ["empty_scan"] for x in archive), "failure code")
    print(
        "OCR refusals, remaining, exact",
        len(archive),
        sum(bool(x["retry"]) for x in archive),
        sum(x["exact"] for x in archive),
    )
    pub = load("public")
    rec = load("admission")
    selected = {
        k for k, v in rec["files"].items() if "sha256" in v and k not in rec["excluded"]
    }
    require(
        set(pub) == selected
        and not any(rec["join"]["intersections_after_filter"].values()),
        "disjoint admission",
    )
    for k in pub:
        require(pub[k]["sha256"] == rec["files"][k]["sha256"], k)
    print("arXiv", dict(Counter(x["status"] for x in pub.values())))
    native = {}
    for panel in ["FP", "FH"]:
        with gzip.open(f"results/v3/predictions/{panel}.jsonl.gz") as f:
            for row in map(json.loads, f):
                native[row["id"]] = row["views"]["native"]
    data = load("analytic")
    require(
        len(data) == len(native) == 121 and sum(x["flag"] for x in data) == 56,
        "field census",
    )
    for x in data:
        view = native[x["id"]]
        require(
            view == x["raw"] and x["score"] == float.fromhex(view["scores"]["fused"]),
            "field scores",
        )
        require((x["score"] > x["cutoff"]) == x["flag"], "field decision")
    require((base / "field.json").is_file(), "Missing GPU replay")
    if (base / "field.json").is_file():
        require(load("summary") == load("prelim"), "field pivot disagreement")
        for v, x in zip(load("field"), data, strict=True):
            import rfc8785

            raw = rfc8785.dumps(v["raw"])
            require(
                x["id"] == v["id"] and v["digest"] == native[v["id"]]["evidence"],
                "frozen digest",
            )
            require(hashlib.sha256(raw).hexdigest() == v["digest"], "feature bundle")
            require(
                all(
                    abs(z - v["weights_times_x"][k]) < 1e-10
                    for k, z in x["weights_times_x"].items()
                ),
                "feature reconstruction",
            )
        print("121 native feature digests and individual weighted terms verified")
    subprocess.run(
        [
            "git",
            "diff",
            "--exit-code",
            "55a0619",
            "--",
            "psxv2",
            "psx25",
            "psx3",
            "psx4",
            "psx45",
            "app",
            "configs",
            "reports",
            "results",
            # Only the new, separately hashed live archive is outside the freeze.
            ":(exclude)results/v45_e2e/metrics_summary.json",
            ":(exclude)results/v45_e2e/predictions.jsonl",
            ":(exclude)results/v45_e2e/SHA256SUMS",
        ],
        check=True,
    )
    print("Frozen paths and catalogs verified")


if __name__ == "__main__":
    main()
