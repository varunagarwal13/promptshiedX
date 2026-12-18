"""Check the published TeX against immutable artifacts without running inference.

Run python paper/verify_paper_numbers.py from any directory in the checkout.
% src markers refer to one-based lines in the frozen catalogs below. After |, zero-based numeric positions select
values from the concatenated evidence lines, in manuscript order. Table
blocks are reconstructed independently, including method ordering and labels.
"""

import json
import re
import subprocess
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEX = HERE / "PromptShieldX_v2.tex"
FUSED = "PromptShieldX-Fused"
HISTORY = "226ba7dbd1d043723b0fd81a24547cb02742f7933bcb1d26ff35c8194b6e96d0"
SOURCES = {
    "A": ("b131718", "reports/v25", "ARCHITECTURE_CHANGELOG.md"),
    "V": ("b131718", "reports/v25", "reports/v25/VALIDATION_TABLES.md"),
    "E": ("d42d6a1", "results/v3", "EVALUATION_REPORT.md"),
    "P": ("d42d6a1", "results/v3", "results/v3/tables/PANELS.md"),
    "T": ("d42d6a1", "results/v3", "results/v3/tables/PAIRED.md"),
    "J": ("d42d6a1", "results/v3", "results/v3/metrics_summary.json"),
    "L": ("8834942", "results/v4", "E2E_ADAPTIVE_SYSTEMS_REPORT.md"),
    "K": ("8834942", "results/v4", "results/v4/metrics_summary.json"),
    "Q": ("0f03736", "results/v45", "PHASE45_PREFLIGHT_REPORT.md"),
    "M": ("0f03736", "results/v45", "results/v45/metrics_summary.json"),
}


# The two approved historical lines travel with the manuscript for portable use.
def evidence():
    data = {}
    catalogs = {}
    for key, (commit, folder, path) in SOURCES.items():
        if folder not in catalogs:
            raw = subprocess.check_output(
                ["git", "show", f"{commit}:{folder}/SHA256SUMS"], cwd=ROOT
            )
            catalogs[folder] = {s[66:]: s[:64] for s in raw.decode().splitlines()}
        content = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        if sha256(content).hexdigest() != catalogs[folder][path]:
            raise ValueError(f"Frozen evidence changed: {path}")
        data[key] = content.decode().splitlines()
    history = ROOT.parent / "RESEARCH_AND_NOVELTY_BLUEPRINT.md"
    excerpt = (HERE / "historical_excerpt.txt").read_text(encoding="utf8").splitlines()
    excerpt_hash = sha256(("\n".join(excerpt) + "\n").encode()).hexdigest()
    if (
        excerpt_hash
        != "47fb6825c61d1124516c881e10662f88636925f9603e7dbcda5177a089ebe753"
    ):
        raise ValueError("Historical excerpt changed")
    if history.exists():
        if sha256(history.read_bytes()).hexdigest() != HISTORY:
            raise ValueError("Historical blueprint digest mismatch")
        lines = history.read_text(encoding="utf8").splitlines()
        if excerpt != [lines[94], lines[106]]:
            raise ValueError("Historical extract mismatch")
    else:
        print("Using the packaged historical excerpt. Full blueprint unavailable.")
    data["B"] = excerpt + [HISTORY]
    return data


def cells(line):
    return [s.strip() for s in line.strip("|").split("|")]


def row(*fields):
    return " & ".join(fields) + r" \\"


PANELS = {
    "Direct": "Direct user requests",
    "Intact": "Intact retrieval",
    "Split": "Split-boundary retrieval",
    "PDF": "Rendered PDF",
    "HTML": "Static HTML",
    "Field": "Combined field",
}
CONTROL = {
    "Direct": "ProtectAI local max",
    "Intact": "ProtectAI local max",
    "Split": "ProtectAI + PSX boundary windows",
    "PDF": "ProtectAI + PSX parser, local max",
    "HTML": "ProtectAI + PSX parser, local max",
    "Field": "ProtectAI + PSX parser, local max",
}
NAMES = {
    "Keyword rules": "Rules",
    "TF-IDF + logistic": "TF--IDF + logistic",
    "Deepset DeBERTa": "Deepset DeBERTa",
    "PIGuard": "PIGuard",
    "ProtectAI 512": "ProtectAI first 512",
    "ProtectAI local max": "ProtectAI local max",
    "ProtectAI + PSX boundary windows": "ProtectAI + joint windows",
    "ProtectAI + PSX parser, 512": "ProtectAI + parser, first 512",
    "ProtectAI + PSX parser, local max": "ProtectAI + parser, local max",
    "PromptShieldX-Solo": "PromptShieldX-Solo",
    FUSED: r"\textbf{PromptShieldX-Fused}",
}


def tables(data):
    blocks = {
        s: []
        for s in ("matched", "fixed", "caps", "ablation", "source", "latency", "ledger")
    }
    summary = json.loads("\n".join(data["J"]))
    if summary["evidence"]["rows"] != 30315 or summary["threshold_fit"]:
        raise ValueError("Holdout size or freeze status mismatch")
    if not any(
        line.startswith("| Fused | 0.1% | 0/6,000 | 0.0000% | 693/836 |")
        for line in data["V"]
    ):
        raise ValueError("Validation row missing")
    for panel, title in PANELS.items():
        start = data["P"].index("## " + title)
        section = (
            "\n".join(data["P"][start + 1 :]).split("\n## ")[0].split("### Achieved")[0]
        )
        records = [cells(s) for s in section.splitlines() if s.startswith("| ")]
        points = {r[1]: r for r in records if r[0] == panel}
        intervals = {r[0]: r for r in records if r[0] in NAMES}
        fused = points[FUSED]
        stored = summary["panels"][panel]["methods"]["fused"]
        if [str(stored[key]) for key in ("n_attack", "n_benign", "fp")] != [
            fused[2],
            fused[3],
            fused[9],
        ]:
            raise ValueError(f"JSON counts disagree with {panel} table")
        if panel != "Field":
            if str(stored["tp"]) != fused[8]:
                raise ValueError(f"Incorrect TP in {panel}")
            for cap, shown in zip(summary["caps_per_10000"], fused[4:8], strict=True):
                score = stored["matched"][str(cap)]
                expected = f"{100 * score['recall']:.2f}" if score["feasible"] else "NA"
                if expected != shown:
                    raise ValueError(f"Incorrect matched recall in {panel} at {cap}")
        pairs = "\n".join(data["T"]).split("### " + title + "\n")[1:]
        tests = {}
        for part in pairs:
            for line in part.split("\n##")[0].splitlines():
                r = cells(line)
                if r[:2] == [FUSED, CONTROL[panel]]:
                    tests[r[2]] = r
        for idx, metric in enumerate(("Recall", "FPR")):
            if metric == "Recall" and panel == "Field":
                continue
            test = tests[metric]
            blocks["fixed"].append(
                row(
                    panel,
                    metric,
                    fused[8 + idx] + "/" + fused[2 + idx],
                    fused[10 + idx],
                    intervals[FUSED][1 + idx],
                    test[3],
                    test[4],
                    test[8],
                )
            )
        if panel in ("PDF", "Field"):
            continue
        if blocks["matched"]:
            blocks["matched"].append(r"\midrule")
        label = panel + " (" + fused[2] + "/" + fused[3] + ")"
        for method, name in NAMES.items():
            if method in points:
                values = [
                    a + " " + b
                    for a, b in zip(points[method][4:8], intervals[method][5:9])
                ]
                blocks["matched"].append(row(label, name, *values))
                label = ""
        for endpoint, cap in zip(
            ("R@.02", "R@.1", "R@.5", "R@1"), ("0.02", "0.1", "0.5", "1.0")
        ):
            test = tests[endpoint]
            blocks["caps"].append(row(panel, cap, test[3], test[4], test[8]))
    for line in data["E"]:
        r = cells(line)
        if (
            len(r) == 9
            and r[1] == FUSED
            and r[2]
            in (
                "clamp indirect",
                "clamp direct",
                "remove specialist",
                "local only",
                "no delta",
                "plain text",
            )
        ):
            blocks["ablation"].append(row(r[0], r[2], r[3], r[4], r[6], r[7]))
        if len(r) == 11 and r[:2] == ["Direct", "Attack source"]:
            blocks["source"].append(row("Direct", r[2], r[3], r[6]))
        if (
            len(r) == 12
            and r[1:3] == [FUSED, "largest"]
            and r[0] in PANELS
            and r[0] != "Field"
        ):
            blocks["source"].append(row(r[0], "omit largest", r[3] + "/" + r[4], r[5]))
    for line in data["E"][66:77]:
        alias, link, prefix, _ = cells(line)
        name = link.split("]")[0].lstrip("[").replace("_", r"\_")
        revision = link.split("/tree/")[1].rstrip(")")
        if not revision.startswith(prefix.strip(chr(96))):
            raise ValueError("Inconsistent dataset revision")
        blocks["ledger"].append(row(alias, name, r"\hashval{" + revision + "}"))
    for line in data["L"]:
        r = cells(line)
        if len(r) == 13 and r[0] in ("Direct", "RAG", "PDF", "HTML"):
            blocks["latency"].append(row(r[0], r[1], r[2], r[4], r[5], r[6], r[8]))
    latency = json.loads("\n".join(data["K"]))["latency"]
    if sum(cell["n"] for cell in latency) != 640 or any(
        cell["errors"] for cell in latency
    ):
        raise ValueError("Timing ledger changed")
    for shown, cell in zip(blocks["latency"], latency, strict=True):
        group = {"D": "Direct", "P": "PDF", "R": "RAG", "H": "HTML"}[cell["group"]]
        triples = [
            "/".join(f"{cell[key][p]:.2f}" for p in ("p50", "p95", "p99"))
            for key in ("middleware_ms", "llm_ms", "client_ms")
        ]
        if (
            row(
                group,
                str(cell["clients"]),
                str(cell["n"]),
                *triples,
                f"{cell['req_per_s']:.3f}",
            )
            != shown
        ):
            raise ValueError(f"Latency disagreement for {group}")
    return {name: "\n".join(rows) for name, rows in blocks.items()}


# These are identifiers, bibliography data, TeX dimensions and column
# selectors, never experimental measurements. Lock the exact numeric tokens.
METADATA = {
    "byline": ["2025", "2025", "9", "2025"],
    "layout": [
        "3",
        "475",
        "1",
        "2",
        "3",
        "1.12",
        "3",
        "1.1",
        "1",
        "1",
        "94",
        "05",
        "1",
        "7",
        "12",
        "69",
        "2",
        "2",
        "2",
        "3",
        "4",
        "5",
        "6",
        "9",
    ],
    "replay": ["3", "4", "45", "13"],
    "bibliography": [
        "2302.12173",
        "2023",
        "2402.06363",
        "2024",
        "2403.14720",
        "2024",
        "2025",
        "10.18653",
        "1",
        "2025",
        "1468",
        "2412.13663",
        "2024",
        "2101.02703",
        "2021",
    ],
}
PINS = {
    "A111": "0ad16344fd1adf2c87c51851ae2c3b08a5a7215cb26f54f08dbc6abae5500595",
    "A316": "90c9989b1a342275dd0d1a95aad283c04e075671",
    "M60": "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b",
    "B3": HISTORY,
}


def numbers(text):
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text.replace("{,}", ","))
    return re.findall(r"\d+(?:\.\d+)*", text)


def audit_text(data, text, checked):
    meta = {key: [] for key in METADATA}
    errors = []
    archived = json.loads("\n".join(data["M"]))["rewrite"]["phase4_observed"]
    total = sum(cell["n"] for cell in archived.values())
    if any(cell["above_native_phase4_cutoff"] for cell in archived.values()):
        raise ValueError("Native threshold exceeded")
    for line in text.splitlines():
        body, sep, loc = line.partition("% src ")
        values = numbers(body)
        if not values:
            continue
        if not sep:
            if body.startswith(r"\byline"):
                kind = "byline"
            elif body.startswith(r"\bibitem"):
                kind = "bibliography"
            elif (
                "psx3.replay" in body or "psx4.replay" in body or "github.com/" in body
            ):
                kind = "replay"
            elif body.lstrip().startswith(("\\", "{", "&")):
                kind = "layout"
            else:
                raise ValueError(f"Missing evidence: {body}")
            meta[kind] += values
            continue
        loc, _, indices = loc.strip().partition(" | ")
        if loc == "SUM":
            allowed = [str(total)]
        else:
            lines = [data[ref[0]][int(ref[1:]) - 1] for ref in loc.split()]
            if loc in PINS:
                if (
                    PINS[loc] not in lines[0]
                    or r"\hashval{" + PINS[loc] + "}" not in body
                ):
                    raise ValueError(f"Incorrect identifier: {body}")
                checked += 1
                continue
            tokens = numbers(" ".join(lines))
            allowed = [tokens[int(index)] for index in indices.split(",")]
            if loc == "L68 L9" and "$-5.56$" not in body:
                errors.append("Signed authority difference changed")
        if values != allowed:
            errors.append((values, allowed, loc, body[:75]))
        checked += len(values)
    for kind, actual in meta.items():
        if actual != METADATA[kind]:
            errors.append((kind, actual))
    if errors:
        raise ValueError(errors)
    print(
        f"PASS: {checked} evidence tokens including table cells and identifiers, "
        f"{sum(map(len, meta.values()))} non-experimental numeric tokens, all accounted for."
    )
    return checked


def verify():
    data = evidence()
    text = TEX.read_text(encoding="utf8")
    checked = 0
    for key, expected in tables(data).items():
        pattern = rf"(?ms)^% begin {key}\n(.*?)\n% end {key}$"
        found = re.findall(pattern, text)
        if found != [expected] or not expected:
            raise ValueError(f"Table mismatch: {key}")
        checked += len(re.findall(r"\d+(?:\.\d+)?", expected))
        text = re.sub(pattern, "", text)
    return audit_text(data, text, checked)


if __name__ == "__main__":
    verify()
