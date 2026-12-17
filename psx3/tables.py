"""Machine-readable estimates and complete human-readable tables."""
from __future__ import annotations

from collections import defaultdict
import csv
from io import StringIO

from psxv2.artifacts import sha_path
from .metrics import CAPS, METRICS
from .panels import LABELS, TITLES, WIDE, methods
from .transport import output, rows

H = ["Panel", "Method", "Attack", "Benign", "R@.02", "R@.1", "R@.5", "R@1",
     "Frozen TP", "Frozen FP", "Recall", "FPR", "AUROC", "AP"]
OPS = {"recall": "Recall", "fpr": "FPR", "auroc": "AUROC", "auprc": "AP",
       "r2": "R@.02", "r10": "R@.1", "r50": "R@.5", "r100": "R@1"}


def pct(a, digits=2, plus=False):
    return "NA" if a is None else format(100*a, ("+" if plus else "")+"."+str(digits)+"f")


def num(a):
    return "NA" if a is None else f"{a:.4f}"


def ci(v, d=2, *, multiplier=100.):
    return "NA" if not v[2] else f"[{multiplier*v[0]:.{d}f}, {multiplier*v[1]:.{d}f}]"


def quoted(x):
    return str(x).replace("|", r"\|").replace("\r", " ").replace("\n", " ")


def table(head, records, *, strings=2):
    data = ["| "+" | ".join(head)+" |",
            "| "+" | ".join(["---"]*strings+["---:"]*(len(head)-strings))+" |"]
    for r in records:
        if len(head) != len(r):
            raise ValueError("Malformed report row")
        data.append("| "+" | ".join(map(quoted, r))+" |")
    return "\n".join(data)


def label(k):
    return LABELS.get(k, k.replace("_", " "))


def render_row(name, key, record):
    return [name, label(key), record["n_attack"], record["n_benign"],
            *[pct(record["matched"][str(k)]["recall"]) for k in CAPS],
            record["tp"] if record["n_attack"] else "NA", record["fp"],
            pct(record["recall"]), pct(record["fpr"], 4), num(record["auroc"]), num(record["auprc"])]


def overall(panels, names, chosen=None):
    return table(H, [render_row(name, method, panels[name]["methods"][method])
                     for name in names for method in methods(name) if not chosen or method in chosen])


def full_metric(record):
    raw = {k: v for k, v in record.items() if k not in ("matched", "ci")}
    for k, item in record["matched"].items():
        raw.update({"cap"+k+"_"+name: x for name, x in item.items()})
    if "ci" in record:
        for k, item in record["ci"].items():
            raw.update({k+"_"+s: b for s, b in zip(("low", "high", "valid"), item, strict=True)})
    return raw


def artifacts(folder, doc):
    base = folder/"tables"
    base.mkdir(exist_ok=True, parents=True)

    def put(name, text):
        with output(base/name) as stream:
            stream.write((text.rstrip()+"\n").encode())

    def csv_export(name, records):
        records = list(records)
        if not records:
            raise ValueError("Refuse empty table "+name)
        cols = list(dict.fromkeys(k for r in records for k in r))
        buf = StringIO()
        writer = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
        writer.writeheader()
        for r in records:
            writer.writerow({k: ("'"+v if isinstance(v, str) and v.startswith(("=", "+", "@", "-"))
                                  else v) for k, v in r.items()})
        put(name+".csv", buf.getvalue())

    panels = doc["panels"]
    csv_export("overall", ({"panel": p, "method": k, **full_metric(panels[p]["methods"][k])}
                           for p in WIDE for k in methods(p)))
    sections = ["# Complete panel results", "Percentages are in percentage units except AUROC and AP, which are fractions. "
                "R@x gives recall at an empirical x% FPR cap. All intervals below are pointwise 95% cluster percentiles. "
                "A cap below the mandatory benign review count is infeasible. NA also marks endpoints without both classes. "
                "The [full-precision CSV](overall.csv) gives achieved TP, FP, achieved FPR, FP budgets, usable bootstrap counts and missing inputs."]
    for p in WIDE:
        panel = panels[p]
        sections.extend(["## "+TITLES[p], f'{panel["n_attack"]:,} attacks, {panel["n_benign"]:,} benign cases and '
                         f'{panel["clusters"]:,} resampling components.', overall(panels, [p])])
        cirows, rankrows = [], []
        for name in methods(p):
            m = panel["methods"][name]
            cirows.append([label(name), *[ci(m["ci"][j], 4 if j in ("fpr", "auroc", "auprc") else 2,
                                        multiplier=1. if j in ("auroc", "auprc") else 100.) for j in METRICS]])
            if panel["n_attack"]:
                rankrows.append([label(name), *[
                    str(m["matched"][str(c)]["tp"])+" / "+str(m["matched"][str(c)]["fp"])
                    if m["matched"][str(c)]["feasible"] else "NA" for c in CAPS]])
        sections.extend(["### Bootstrap intervals", table(["Method", *[OPS[v] for v in METRICS]],
                                                          cirows, strings=1)])
        if rankrows:
            sections.extend(["### Achieved true positives / false positives",
                             table(["Method", "0.02%", "0.1%", "0.5%", "1.0%"], rankrows, strings=1)])
    conditional = {p: summary["common_success"] for p, summary in panels.items()
                   if "common_success" in summary}
    if conditional:
        sections.extend(["## Diagnostic on common scorable inputs",
                         "The following rows remove every input unavailable to any primary method in its panel. "
                         "This comparison isolates ranking after extraction. Operational tables above still charge "
                         "all benign reviews and deny detection credit on failed attacks.",
                         overall(conditional, list(conditional)),
                         "[Full precision and bootstrap intervals](conditional.csv)"])
        csv_export("conditional", ({"panel": p, "method": k, **full_metric(panel["methods"][k])}
                                   for p, panel in conditional.items() for k in methods(p)))
    put("PANELS.md", "\n\n".join(sections))

    titles = {"attack_source": "Attack origins", "attack_style": "Style proxies",
              "attack_family": "Attack families", "host": "Host origins", "layer": "Placement",
              "projection": "Consumer exposure", "benign_source": "Benign origins",
              "pairing": "Matched twins", "drop": "Omit one component"}
    guide = ["# Breakdown by source, family, style and component", "R@x, recall and FPR use percentages. AUROC and AP use fractions. "
             "Attack slices share a panel's full benign pool. Their FPR is consequently identical for a given panel and method. "
             "The benign-source rows have no positives. Host, layer, exposure and twin rows use their own negatives. "
             "A cap with fewer than one allowed FP gives zero-FP recall. NA covers single-class and infeasible comparisons. "
             "All slices are descriptive. [Full precision](strata.csv) includes the actual integer budgets and achieved counts."]
    strata_csv = []
    for p in WIDE:
        if p == "Authority":
            continue
        group = defaultdict(list)
        for r in rows(folder/"strata"/(p+".jsonl.gz")):
            group[r["axis"]].append([r["value"], *render_row(p, r["method"], r)[1:]])
            strata_csv.append({"panel": p, **full_metric(r)})
        page = [f"# {TITLES[p]} by source and component", guide[1]]
        for axis, title in titles.items():
            if group.get(axis):
                page.extend(["## "+title, table(["Stratum", *H[1:]], group[axis])])
        put(p+"_strata.md", "\n\n".join(page))
        guide.append(f"## [{TITLES[p]}](./{p}_strata.md)")
        for axis in ("attack_source", "attack_style", "host", "drop"):
            if group.get(axis):
                guide.extend(["### "+titles[axis], table(["Stratum", *H[1:]], group[axis])])
    put("SOURCES.md", "\n\n".join(guide))
    csv_export("strata", strata_csv)
    for name in ("calibration", "localization", "contrasts", "twins", "paired_differences"):
        csv_export(name, ({"panel": p, **r} for p in WIDE for r in panels[p][name]))
    csv_export("authority", ({"method": k, **v} for k, v in panels["Authority"]["authority"].items()))
    csv_export("tests", doc["paired_tests"])
    significance = ["# Paired comparisons", "All changes are PSX minus comparator in percentage points. "
                    "A positive FPR change means more false alarms. Better and worse count individual correct decisions unique to each side. "
                    "McNemar assumes independent rows. Component sign-flip permutation is primary. "
                    "Holm adjustment runs separately per procedure and endpoint family across all methods, panels and controls. "
                    "Intervals are pointwise paired component percentiles. Empirical-cap tests condition on the observed cuts. "
                    "The bootstrap recomputes these cuts in each resample. [Full details](tests.csv) record the number of assignments, discordant components and usable draws."]
    for family in ("frozen", "empirical_caps", "supplemental"):
        significance.append(f"## {family.replace('_',' ').title()} with {doc['holm_families'][family]} tests")
        for p in WIDE:
            entries = []
            for r in doc["paired_tests"]:
                if r["panel"] != p or r["family"] != family:
                    continue
                entries.append([label(r["method"]), label(r["reference"]), OPS[r["metric"]],
                                pct(r["delta"], 4, plus=True), ci(r["ci"], 4), r["better"], r["worse"],
                                *[f"{r[k]:.5g}" for k in ("permutation", "permutation_holm",
                                                         "mcnemar", "mcnemar_holm")]])
            if entries:
                significance.extend(["### "+TITLES[p],
                                     table(["PSX", "Control", "Endpoint", "Change", "95% CI", "Better",
                                            "Worse", "Perm p", "Holm p", "McN p", "Holm p"], entries, strings=3)])
    put("PAIRED.md", "\n\n".join(significance))
    return {path.name: sha_path(path) for path in sorted(base.iterdir()) if path.is_file()}
