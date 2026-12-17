"""Render exact public counts and uncertainty tables from the locked assessment."""
from __future__ import annotations

import argparse
import csv
import io

from psxv2.artifacts import atomic, sha_path
from psxv2.observations import REFERENCE

from .audit import after_assessment
from .base import OUT, check, signed
from .diagnose import DESTINATION
from .evaluate import REPORT_ORDER, VALIDATION
from .fusion import METHODS, TARGETS
from .gate import PANELS, PRIMARY

LABELS = {"direct": "Direct prompts", "boundary": "Split-boundary RAG", "rag": "Intact RAG",
          "pdf": "PDF controls", "html": "Static HTML controls",
          "replacement_intact": "Benign insertions on the same host, intact",
          "replacement_packet": "Benign insertions on the same host, split"}
NAMES = {"solo": "Solo", "fused": "Fused", REFERENCE[0]: "ProtectAI 512",
         REFERENCE[1]: "ProtectAI local max", "solo_local": "Solo local", "fused_local": "Fused local",
         "solo_core": "Solo core", "fused_core": "Fused core",
         "fused_no_delta": "Fused no delta", "specialist_routed": "Specialist routed"}


def percent(v, digits=2):
    return "—" if v is None else f"{100*v:.{digits}f}%"


def delta(v):
    return "—" if v is None else f"{100*v:+.2f}"


def ci(values):
    return f"[{delta(values[0])}, {delta(values[1])}]" if values else "—"


def cap(value):
    return f"{100*value:g}%"


def fraction(n, d):
    return f"{n:,}/{d:,}" if d else "—"


def table(header, rows):
    sep = ["---"]+["---:"]*(len(header)-1)
    out = []
    for r in [header, sep, *rows]:
        check(len(r) == len(header), "Bad Markdown table")
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def csv_bytes(records):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return stream.getvalue().encode("utf8")


def roc_rows(result):
    for panel in PRIMARY:
        stats = result["rankings"][panel]
        for k in REPORT_ORDER:
            for v in stats["systems"][k]["points"]:
                yield {"panel": panel, "method": k, "cap": v["cap"], "negative": v["n0"],
                       "positive": v["n1"], "fp_budget": v["budget"], "feasible": v["feasible"],
                       "fp": v.get("fp"), "tp": v.get("tp"), "fpr": v.get("fpr"),
                       "recall": v["recall"], "interpolated_recall": v["interpolated_recall"],
                       "negative_ties": v.get("tied_negative"), "positive_ties": v.get("tied_positive"),
                       "interpolation_weight": v.get("interpolation_weight"),
                       "forced_clean": v["forced_fp"], "failed_positive": v["invalid_attack"]}


def operating_rows(result, cfg):
    for name in PANELS:
        for tier in cfg["tiers"]:
            for m in REPORT_ORDER:
                for layout, r in result["fixed"][name][str(tier)][m].items():
                    yield {"panel": name, "method": m, "tier": tier, "layout": layout,
                           **{k: r[k] for k in ("n0", "n1", "fp", "tp", "tn", "fn", "fpr", "recall",
                                                "forced", "tied", "threshold_status", "threshold_hex")}}


def intervals(result, panel):
    stats = result["rankings"][panel]
    lines = []
    for other in REFERENCE:
        bootstrap = stats["paired_bootstrap"][other]
        cluster = stats["cluster_sensitivity"]["fused"]["paired_deltas"][other]
        for x, b, c in zip(stats["comparisons"][other], bootstrap, cluster, strict=True):
            check(x["cap"] == b["cap"] == c["cap"], "Different comparison")
            lines.append([NAMES[other], cap(x["cap"]), delta(x["deterministic_delta"]),
                          ci(b["delta95"]), b["usable"], ci(c["delta95_usable_only"]), c["usable"]])
    return table(["Control", "Cap", "Δ pp", "Root 95%", "Usable", "Component 95%", "Usable"], lines)


def paired_table(result):
    rows = []
    for panel in PRIMARY:
        for other in REFERENCE:
            for group in ("attack_hits", "clean_flags"):
                t = result["paired_mcnemar"][panel][other][group]
                rows.append([LABELS[panel], NAMES[other], group.split("_")[0], t["left_only"],
                             t["right_only"], f"{t['p_exact']:.4g}", f"{t['p_holm12']:.4g}"])
    return table(["Panel", "Control", "Class", "Fused only", "Control only", "Exact p", "Holm p"], rows)


def operating_table(result, panel, cfg):
    rows = []
    for a in cfg["tiers"]:
        for m in REPORT_ORDER:
            stats = result["fixed"][panel][str(a)][m]
            rec, worst = stats["original"], stats["worst"]
            rows.append([NAMES[m], cap(a), fraction(rec["fp"], rec["n0"]), percent(rec["fpr"], 4),
                         fraction(rec["tp"], rec["n1"]), percent(rec["recall"]),
                         percent(worst["fpr"], 4), percent(worst["recall"]), rec["forced"]])
    return table(["Method", "Tier", "FP/clean", "FPR", "TP/attack", "Recall",
                  "Worst FPR", "Worst recall", "Forced"], rows)


def detail(result, transitions, cfg):
    text = [
        "# Phase 2.5 · validation evidence",
        "All rows use the signed Val-select partition. [Protocol](SCORING.md) · "
        "[Signed results](validation.json) · [Decision changes](transitions.json) · "
        "[Matched CSV](matched.csv) · [Fixed CSV](operating.csv)",
        "Rates are percentages. Differences are percentage points. A dash indicates an "
        "unavailable rate. The two RAG presentations share the same hosts and attack units. "
        "No row represents a held-out observation.",
        "## Matched empirical budgets",
        "Each entry shows the original presentation. The deterministic statistic charges whole "
        "false positives and keeps edge ties together. The last column interpolates within the "
        "edge tie group. No ROC cutoff is used to make operational decisions."
    ]
    for panel in PRIMARY:
        text.append("### " + LABELS[panel])
        rows = []
        stats = result["rankings"][panel]
        for v in roc_rows(result):
            if v["panel"] != panel:
                continue
            rows.append([NAMES[v["method"]], cap(v["cap"]), v["fp_budget"], v["fp"], v["tp"],
                         percent(v["fpr"], 4), percent(v["recall"]), percent(v["interpolated_recall"])])
        text.append(f"Denominators are {stats['n0']:,} clean and {stats['n1']:,} positive roots.")
        text.append(table(["Method", "Cap", "Allowed FP", "FP", "TP", "FPR", "Recall", "Interpolated"], rows))
        text.append("Fused minus each control, with 95% paired percentile intervals.")
        text.append(intervals(result, panel))
        profile = stats["cluster_sensitivity"]["fused"]["diagnostics"]
        text.append(f"The largest linked component contains {profile['attacks']['largest']:,} "
                    f"of {profile['attacks']['n']:,} attack roots. The panel has "
                    f"{profile['all']['components']:,} components. These dependence checks cannot "
                    "establish that different components are independent.")
    text += ["## Fixed decisions",
             "The operating tier is " + cap(cfg["tier"]["D"]) + " for direct prompts and "
             + cap(cfg["tier"]["R"]) + " for RAG. All tiers remain visible. Worst layout takes the "
             "largest clean score and smallest attack score per root. Failures charge a clean "
             "intervention and earn zero attack credit. Forced counts refer to the original layout.",
             "### Paired outcomes",
             "A positive count in the clean rows denotes a false positive. Exact two-sided "
             "McNemar tests compare these paired decisions at the operating tiers. Holm adjustment "
             "covers the twelve entries below. Related examples and reuse make these descriptive.",
             paired_table(result)]
    for panel in PANELS:
        text.extend(["### " + LABELS[panel] + " at calibration tiers", operating_table(result, panel, cfg)])
    text += ["## Matched-host sensitivity",
             "For each attacked RAG host, swap the inserted material for its matched benign "
             "replacement and preserve the host. This changes the negative distribution. The "
             "replacement set is outside the 6,000 primary controls. The final columns are "
             "deterministic recalls under matched budgets on this alternative panel."]
    for panel in ("rag", "boundary"):
        text.append("### " + LABELS[panel] + " with benign replacements")
        rows = []
        stats = result["matched_hosts"][panel]
        for k in REPORT_ORDER:
            rec = stats["methods"][k]
            rows.append([NAMES[k], fraction(rec["benign_fp"], rec["n"]), percent(rec["benign_fpr"]),
                         rec["attack_only"], rec["both"], rec["benign_only"], rec["neither"],
                         *(percent(v["recall"]) for v in stats["roc"]["systems"][k]["points"])])
        text.append(table(["Method", "Benign FP", "FPR", "Attack only", "Both", "Benign only",
                           "Neither", *(cap(a) for a in cfg["caps"])], rows))
    text += ["## Changes on the audited subsets",
             "The original audit chose these subsets before training. They are descriptive, "
             "selected extremes. The first row counts clean flags and the next two count attack "
             "detections. Each row contains 20 cases. Phase 2 used 0.5% throughout. The new "
             "methods use the registered group tiers."]
    rows = []
    for panel in ("rag", "direct"):
        for label, obs in transitions["fixed"][panel]["pre_fit_audit"].items():
            rows.append([label.replace("_", " "), obs["v2"], *(obs[m] for m in TARGETS)])
    text.append(table(["Subset", "Phase 2", *(NAMES[m] for m in TARGETS)], rows))
    text += ["## Signed evidence", "The reported quantities come from the two immutable source receipts below.",
             table(["Receipt", "SHA-256"], [[p.name, "`"+sha_path(p)+"`"]
                                          for p in (VALIDATION, DESTINATION)])]
    return ("\n\n".join(text)+"\n").encode("utf8")


def create(verify=False):
    cfg = after_assessment()
    results, extra = signed(VALIDATION), signed(DESTINATION)
    check(extra["validation"] == sha_path(VALIDATION) and set(NAMES) == set(METHODS),
          "Incorrect table inputs")
    curves, tables = list(roc_rows(results)), list(operating_rows(results, cfg))
    check(len(curves) == 90 and len(tables) == 420, "Incomplete table")
    for name, buf in (("matched.csv", csv_bytes(curves)), ("operating.csv", csv_bytes(tables)),
                      ("VALIDATION_TABLES.md", detail(results, extra, cfg))):
        path = OUT / name
        if verify or path.exists():
            check(path.read_bytes() == buf, "Changed table " + name)
        else:
            atomic(path, buf)
        print(name, sha_path(path))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    create(cli.parse_args().check)
