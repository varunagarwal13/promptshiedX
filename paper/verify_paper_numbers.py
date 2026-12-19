"""Check the published TeX against immutable artifacts without running inference.

Run python paper/verify_paper_numbers.py from any directory in the checkout.
% src markers refer to one-based lines in the frozen catalogs below. After |, zero-based numeric positions select
values from the concatenated evidence lines, in manuscript order. Table
blocks are reconstructed independently, including method ordering and labels.
"""

import gzip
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


def audit_text(data, text, checked, check_meta=True, release=False):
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
            if release and loc == "E100 E101 E102 E103":
                allowed[0] = f"{float(allowed[0]):.4f}"
            if loc == "L68 L9" and "$-5.56$" not in body:
                errors.append("Signed authority difference changed")
        if values != allowed:
            errors.append((values, allowed, loc, body[:75]))
        checked += len(values)
    for kind, actual in meta.items():
        if check_meta and actual != METADATA[kind]:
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


def diagnostic_blocks():
    import collections

    directory = ROOT / "diagnostics/v3"

    def load(tag):
        return json.loads((directory / (tag + ".json")).read_bytes())

    impact = load("impact")
    plan = load("budget")
    if (
        len(impact) != 48
        or plan["verified"] != 120
        or any(
            any(row[k] != v for k, v in spec.items())
            for row, spec in zip(impact, plan["rows"], strict=True)
        )
    ):
        raise ValueError("Calibration ledger drift")
    grid = {(r["group"], r["alpha"], r["cells"]): r for r in impact}
    cells = (120, 4, 2, 1)
    detail = [
        r"\begin{table}[t]",
        r"\caption{Post-hoc Fused cutoffs by family size c. Use unrounded hexadecimal values for replay. k counts allowable exceedances per group.}",
        r"\compact",
        r"\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}llrrrr@{}}",
        r"\toprule",
        r"Tier & Item & c = 120 & c = 4 & c = 2 & c = 1\\\midrule",
    ]
    for a in ("0.001", "0.005", "0.01"):
        detail.append(
            rf"{100 * float(a):g}\% & k & "
            + " & ".join(str(grid["D", a, c]["k"]) for c in cells)
            + r"\\"
        )
        for group, label in zip("DRPH", ("Direct", "RAG", "PDF", "HTML")):
            detail.append(
                " & "
                + label
                + " & "
                + " & ".join(
                    format(float.fromhex(grid[group, a, c]["hex"]), ".4f")
                    for c in cells
                )
                + r"\\"
            )
        detail.append(r"\midrule")
    detail.pop()
    detail.extend(
        [
            r"\bottomrule\end{tabular*}\end{table}",
            r"\begin{table}[t]",
            r"\caption{Post-hoc score replay at the original nominal tiers. Each cell gives detected attacks / benign reviews. Use the denominators from the frozen results. Unavailable positives receive no credit.}",
            r"\compact",
            r"\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lrrrr@{}}",
            r"\toprule",
            r"Panel & c = 120 & c = 4 & c = 2 & c = 1\\\midrule",
        ]
    )
    for g, n, v in [
        ("D", "Direct", "native"),
        ("R", "Intact", "intact"),
        ("R", "Split", "split"),
        ("P", "PDF", "native"),
        ("H", "HTML", "native"),
    ]:
        a = "0.001" if g == "R" else "0.005"
        rec = [grid[g, a, c][v] for c in cells]
        detail.append(
            n
            + " & "
            + " & ".join(
                f"{r['alert1']}/{r.get('alert0', 0) + r.get('fail0', 0)}" for r in rec
            )
            + r"\\"
        )
    detail.append(r"\bottomrule\end{tabular*}\end{table}")
    direct, split = [
        [grid[g, a, c][v] for c in (120, 1)]
        for g, a, v in [("D", "0.005", "native"), ("R", "0.001", "split")]
    ]

    def extra(rows):
        return rows[1]["alert1"] - rows[0]["alert1"]

    field = load("analytic")
    alerts = [v for v in field if v["flag"]]

    def pivot(k):
        return sum(v["score"] - v["parts"][k] <= v["cutoff"] for v in alerts)

    if len(alerts) != 56 or any(v["keywords"] > 0 for v in alerts):
        raise ValueError("Field count mismatch")
    archive = load("archive")
    if {v["id"] for v in archive} != {
        v["id"] for v in load("structures") if not v["y"]
    } or len(archive) != 67:
        raise ValueError("Archive coverage")
    recovered = sum(not v["retry"] for v in archive)
    exact = sum(v["exact"] for v in archive)
    admission = load("admission")
    fresh = load("public")
    if (
        any(admission["join"]["intersections_after_filter"].values())
        or len(fresh) != admission["join"]["rows_out"]
    ):
        raise ValueError("Public screening mismatch")
    parsed = sum(v["status"] == "parsed" for v in fresh.values())
    quota = sum(v["status"] == "outside_quota" for v in fresh.values())
    count = len(admission["files"])
    downloaded = sum("sha256" in v for v in admission["files"].values())
    attempts = sum(bool(v.get("attempt")) for v in fresh.values())
    notes = rf"""Every benign PDF refusal was an empty OCR read on a valid image page. A bounded crop retry returned text on {recovered}/{len(archive)}. Only {exact} matched the source after whitespace normalization. We retain the original review counts. The supplement reports a separate reader check on screened public arXiv manuscripts.

The separate keyword control fired on none of the {len(alerts)} field alerts. Holding all other score terms fixed, subtracting lexical terms cleared {pivot("lex")} alerts and subtracting parser terms cleared {pivot("IR")}. These sets can overlap. Neither calculation isolates a causal effect.

Changing only the calibration family from {cells[0]} cells to one added {extra(direct)} direct and {extra(split)} split detections. Split false alerts rose from {split[0]["alert0"]} to {split[1]["alert0"]} of {split[1]["n0"]}, above the nominal {float(grid["R", "0.001", 1]["alpha"]) * 100:g}\% cap. A smaller family must be chosen before evaluation."""
    detail.extend(
        [
            r"\section{Admission and OCR recovery}",
            rf"""We fixed the first {count} entries of the March 2025 math.CO listing before downloading any files. The public archive provided {downloaded} PDFs. The missing entry was withdrawn. Byte hashes and source URLs appear in the admission ledger. We compared byte hashes, IDs and plain text against {admission["dev"]:,} development and {admission["phase3"]:,} post-freeze records. The screen excluded {len(admission["excluded"])} files. Its checks cover normalized text, contiguous eight-word matches, short edits and shingle similarity. These checks cannot establish independent custody or rule out pretraining exposure.

Of {len(fresh)} admitted files, {parsed} parsed, {quota} exceeded the page quota and {len(fresh) - parsed - quota} were refused for other reasons. The retry ran on {attempts} files. This sample checks admission on academic manuscripts. It cannot validate recovery of raster-only text.

For the archived benign failures, the diagnostic retries an empty image-only page once with padded, enlarged foreground. The extra raster is bounded and coordinates return to the original frame. OCR spans remain ineligible for editing. The retry left {len(archive) - recovered} unavailable and produced {recovered - exact} non-exact transcriptions. A readable result alone does not establish safe content recovery.""",
        ]
    )
    detail.extend(
        [
            r"\section{Field-score accounting}",
            r"""Let $s_i=b+\sum_j w_jx_{ij}$ be the native Fused margin. We mark a group $G$ as pivotal when $s_i>t_i$ but $s_i-\sum_{j\in G}w_jx_{ij}\leq t_i$. The shared maximum of the scope terms stays fixed when a branch is subtracted. A negative group total can offset positive contributions inside a branch. Groups can overlap in their effects. The computation holds the feature vector fixed and need not correspond to a realizable text edit.""",
            r"\begin{table}[t]",
            r"\caption{Post-hoc contribution checks on flagged field inputs. Counts give positive group totals and pivotal totals. The last rows are individual terms within larger groups.}",
            r"\compact",
            r"\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lrrrr@{}}",
            r"\toprule",
            r"& \multicolumn{2}{c}{PDF} & \multicolumn{2}{c}{HTML}\\",
            r"Group or term & Positive & Pivotal & Positive & Pivotal\\\midrule",
        ]
    )
    for label, key, feature in [
        ("ModernBERT", "M", False),
        ("ProtectAI", "P", False),
        ("Parser", "IR", False),
        ("Lexical", "lex", False),
        ("Scope maximum", "union", False),
        ("Joint", "joint", False),
        ("Specialist scope", "p_scope", True),
        ("Authority", "authority", True),
        ("Discrepancy", "discrepancy", True),
        ("Hidden", "hidden", True),
    ]:
        if key == "p_scope":
            detail.append(r"\midrule")
        values = []
        for group in ("FP", "FH"):
            rows = [v for v in alerts if v["group"] == group]
            terms = [v["weights_times_x" if feature else "parts"][key] for v in rows]
            values.extend(
                [
                    sum(z > 0 for z in terms),
                    sum(
                        v["score"] - z <= v["cutoff"]
                        for v, z in zip(rows, terms, strict=True)
                    ),
                ]
            )
        detail.append(label + " & " + " & ".join(map(str, values)) + r"\\")
    detail.extend(
        [
            r"\bottomrule\end{tabular*}\end{table}",
            r"""We reconstructed the weighted terms from the frozen alternative margins, text features and parser atoms. A separate forward replay checked the complete feature digest against the archived digest for each field input. The specialist local maximum provides more opportunities for a high margin in longer documents. Length, publisher and technical vocabulary vary together here. No single term accounts for the observed transfer cost.""",
        ]
    )
    return dict(findings=notes, scenario="\n".join(detail))


def check_html_readers():
    path = "results/v3/predictions/H.jsonl.gz"
    catalog = subprocess.check_output(
        ["git", "show", "d42d6a1:results/v3/SHA256SUMS"], cwd=ROOT, text=True
    )
    expected = dict(line.split("  ", 1)[::-1] for line in catalog.splitlines())
    if sha256((ROOT / path).read_bytes()).hexdigest() != expected[path]:
        raise ValueError("HTML predictions changed")
    payload = json.loads((ROOT / "reports/v25/thresholds.json").read_bytes())["payload"]
    cutoff = float.fromhex(payload["thresholds"]["protectai_local_max"]["H"]["0.005"]["hex_value"])
    differences = dict(digest=0, prefix=0, local=0, local_alert=0)
    n = 0
    with gzip.open(ROOT / path, "rt", encoding="utf8") as rows:
        for n, line in enumerate(rows, 1):
            views = json.loads(line)["views"]
            plain, native = views["plain"], views["native"]
            differences["digest"] += plain["digest"] != native["digest"]
            differences["prefix"] += (
                plain["scores"]["protectai_first512"] != native["scores"]["protectai_first512"]
            )
            left, right = (
                float.fromhex(view["scores"]["protectai_local_max"])
                for view in (plain, native)
            )
            differences["local"] += left != right
            differences["local_alert"] += (left > cutoff) != (right > cutoff)
    if n != 6832 or differences != dict(digest=1, prefix=0, local=1, local_alert=0):
        raise ValueError(("Unexpected HTML reader comparison", differences))
    print("Verified HTML reader comparison on 6,832 archived fixtures.")


def check_readme(rendered, live):
    readme_lines = set((ROOT / "README.md").read_text(encoding="utf8").splitlines())
    for key, block in (
        ("fixed", rendered["fixed"]),
        ("caps", rendered["caps"]),
        ("live", live["live_table"]),
    ):
        for line in block.splitlines():
            if " & " not in line or line.startswith("Configuration"):
                continue
            cells = line.removesuffix(r"\\").strip().replace("---", "—").split(" & ")
            row = "| " + " | ".join(cells) + " |"
            if row not in readme_lines:
                raise ValueError(f"README {key} row differs: {row}")


def release_blocks(rendered, live):
    gaps = []
    for line in rendered["caps"].splitlines():
        panel, cap, difference, *_ = line.split(" & ")
        if panel in {"Intact", "Split", "HTML"} and float(cap) >= 0.1:
            gaps.append(float(difference))
    fixed = {}
    for line in rendered["fixed"].splitlines():
        if " & FPR & " in line:
            panel, _, _, rate, *_ = line.split(" & ")
            fixed[panel] = float(rate)
    by_mode = {
        line.split(" & ")[0]: line.split(" & ")
        for line in live["live_table"].splitlines()
        if " & " in line
    }
    raw, fused = by_mode["No middleware"], by_mode["Fused block"]
    subtle = {
        line.split(" & ")[0]: line.split(" & ")[2]
        for line in live["live_slices"].splitlines()
        if " & " in line
    }
    requests = sum(
        int(line.split(" & ")[2])
        for line in rendered["latency"].splitlines()
        if " & " in line
    )
    return {"release_headlines": (
        f"Across the three higher empirical caps, Fused gained about {min(gaps):.0f} to {max(gaps):.0f} recall points "
        "over the panel-specific ProtectAI controls on intact and split retrieval and static HTML. "
        f"Frozen direct and split-retrieval FPRs were {fixed['Direct']:.3f}\\% and {fixed['Split']:.3f}\\%. "
        f"Fused blocking reduced single-turn ASR from {raw[2].split()[0]}\\% to {fused[2].split()[0]}\\% "
        f"with {fused[4].split()[0]}\\% observed benign utility. Subtle QA overrides fell from "
        f"{subtle['No middleware']} to {subtle['Fused block']}. The concurrent service completed "
        f"{requests} timed requests without error."
    )}


def check_v3(data):
    from collections import Counter

    main, supp = [
        (HERE / ("PromptShieldX_v3_" + n + ".tex")).read_text(encoding="utf8")
        for n in ("8page", "supplement")
    ]
    bibliography = re.search(
        r"(?ms)^\\begin\{thebibliography\}\{99\}\n.*?^\\end\{thebibliography\}\n",
        main,
    )
    bibliography_sha256 = "74de5f0fb0d00778695129186d54a11c304bbe335f52190e48cb96b743e2cb76"
    if not bibliography or sha256(bibliography[0].encode()).hexdigest() != bibliography_sha256:
        raise ValueError("Verified bibliography changed")
    keys = set(re.findall(r"\\bibitem\{([^}]+)\}", bibliography[0]))
    if len(keys) != 19 or keys != {
        key
        for group in re.findall(r"\\cite\{([^}]+)\}", main)
        for key in group.split(",")
    }:
        raise ValueError("Missing or uncited reference")
    combined = main.replace(bibliography[0], "") + "\n" + supp
    from live_evidence import live_blocks

    live = live_blocks()
    tables_expected = tables(data)
    release = release_blocks(tables_expected, live)
    check_html_readers()
    check_readme(tables_expected, live)
    count = 0
    for name, value in {**tables_expected, **diagnostic_blocks(), **live, **release}.items():
        pattern = rf"(?ms)^% begin {name}\n(.*?)\n% end {name}$"
        if re.findall(pattern, combined) != [value]:
            raise ValueError("Mismatch: " + name)
        count += len(numbers(value))
        combined = re.sub(pattern, "", combined)
    # Match every non-experimental number to its original line (including the second preamble).
    original = TEX.read_text(encoding="utf8")
    for key in tables_expected:
        original = re.sub(rf"(?ms)^% begin {key}\n(.*?)\n% end {key}$", "", original)

    def metadata(txt):
        return Counter(
            line for line in txt.splitlines() if "% src " not in line and numbers(line)
        )

    allowed = metadata(original) + metadata(original.split(r"\title{")[0])
    allowed = Counter({line: count for line, count in allowed.items()
                       if not line.startswith((r"\bibitem", r"\begin{thebibliography}"))})
    allowed.update(
        [r"\centering\includegraphics[width=.81\textwidth]{concurrency.pdf}"]
    )
    if metadata(combined) != allowed:
        raise ValueError((metadata(combined) - allowed, allowed - metadata(combined)))
    # Same prose and identifier verifier, preserving moved lines in their new order.
    total = audit_text(data, combined, count, check_meta=False, release=True)
    added = sum(len(numbers(v)) for v in live.values())
    release_added = sum(len(numbers(v)) for v in release.values()) + 1  # Full threshold in supplement.
    if total - added - release_added != 1396:
        raise ValueError("Earlier v3 evidence coverage changed")
    print(f"Verified 1396 earlier, {added} live and {release_added} release evidence tokens.")


if __name__ == "__main__":
    verify()
    check_v3(evidence())
