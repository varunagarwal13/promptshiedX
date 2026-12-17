"""Draw reproducible SVG comparisons from the signed validation evidence."""
from __future__ import annotations

import argparse
import math
from html import escape
from xml.etree import ElementTree as ET

from psxv2.artifacts import atomic, sha_path
from psxv2.observations import REFERENCE

from .audit import after_assessment
from .base import OUT, check, signed
from .evaluate import VALIDATION
from .gate import PRIMARY
from .tables import LABELS, NAMES, cap, ci, delta

CHART = OUT / "paired_recall.svg"
LIGHT, INK, MUTED = "#ecf1f4", "#142c44", "#4e6475"
PRIMARY_CI, SECONDARY_CI = "#09676d", "#875121"


def series(results, panel, control):
    estimated = results["rankings"][panel]
    gaps = estimated["comparisons"][control]
    iid = estimated["paired_bootstrap"][control]
    related = estimated["cluster_sensitivity"]["fused"]["paired_deltas"][control]
    for a, b, c in zip(gaps, iid, related, strict=True):
        check(a["cap"] == b["cap"] == c["cap"], "Unpaired plot coordinate")
        yield a["cap"], a["deterministic_delta"], b["delta95"], c["delta95_usable_only"]


def render(results):
    check(results["role"] == "val_select" and not results["release"], "Wrong result scope")
    observed = {(panel, control): list(series(results, panel, control))
                for panel in PRIMARY for control in REFERENCE}
    values = [0.]
    for rows in observed.values():
        for _, estimate, first, second in rows:
            if estimate is not None:
                values.extend((estimate, *(first or []), *(second or [])))
    check(all(map(math.isfinite, values)), "Nonfinite plotting interval")
    lo = min(-5, 5*math.floor(min(values)*20))
    hi = max(5, 5*math.ceil(max(values)*20))
    step = next(step for step in (1, 2, 5, 10, 20, 25, 40, 50) if (hi-lo)/step <= 6)
    lo = math.floor(lo/step)*step
    hi = math.ceil(hi/step)*step
    x0, width = (285, 782), 374
    height = 870
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="{height}" '
           f'viewBox="0 0 1280 {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">Fused minus ProtectAI at matched false positive caps</title>',
           '<desc id="desc">Percentage point recall differences on the reused validation sample, '
           'with paired root and whole-component 95 percent percentile intervals. The numerical '
           'values and replication counts are in VALIDATION_TABLES.md.</desc>',
           '<rect width="1280" height="100%" fill="#ffffff"/>',
           '<g font-family="Arial, Helvetica, sans-serif" font-variant-numeric="tabular-nums">']

    def text(x, y, message, size=17, fill=INK, *, weight=400, anchor="start"):
        svg.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" text-anchor="{anchor}">{escape(str(message))}</text>')

    def line(x, y, xx, yy, fill, thickness=1):
        svg.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{xx:.2f}" y2="{yy:.2f}" '
                   f'stroke="{fill}" stroke-width="{thickness}" stroke-linecap="round"/>')

    def dot(x, y):
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5.4" fill="{INK}" '
                   'stroke="#ffffff" stroke-width="1.4"/>')

    def position(column, percentage_points):
        return x0[column] + width*(percentage_points-lo)/(hi-lo)

    def whisker(column, pair, y, color, stroke):
        if not pair:
            return
        a, b = (position(column, 100*x) for x in pair)
        line(a, y, b, y, color, stroke)
        for x in (a, b):
            line(x, y-3.5, x, y+3.5, color, 1.6)

    text(36, 40, "PROMPTSHIELDX   /   PHASE 2.5   /   VALIDATION ONLY", 15, PRIMARY_CI, weight=700)
    text(36, 85, "Recall difference at matched false positive caps", 33, weight=700)
    text(36, 117, "Fused minus each control in percentage points. Positive differences favor Fused.", 19, MUTED)
    dot(43, 155)
    text(60, 161, "Observed difference", 17)
    line(309, 155, 350, 155, PRIMARY_CI, 4)
    text(363, 161, "Root bootstrap, 95%", 17)
    line(655, 155, 696, 155, SECONDARY_CI, 2.4)
    text(710, 161, "Whole-component bootstrap, 95%", 17)
    line(36, 183, 1244, 183, INK, 1.6)
    text(36, 218, "Panel", 18, weight=700)
    text(237, 218, "Cap", 18, weight=700, anchor="end")
    for j, control in enumerate(REFERENCE):
        text(x0[j], 218, "vs. " + NAMES[control], 19, weight=700)
        text(x0[j]+width+82, 218, "Δ pp", 17, weight=700, anchor="end")
    for i, panel in enumerate(PRIMARY):
        y = 261+i*171
        if i % 2 == 0:
            svg.append(f'<rect x="24" y="{y}" width="1232" height="171" fill="#f5f8fa"/>')
        else:
            line(24, y, 1256, y, LIGHT)
        label = "Split RAG" if panel == "boundary" else LABELS[panel]
        text(36, y+34, label, 18, weight=700)
        stats = results["rankings"][panel]
        text(36, y+79, f"{stats['n0']:,} clean", 16, MUTED)
        text(36, y+101, f"{stats['n1']:,} attacks", 16, MUTED)
        for j, control in enumerate(REFERENCE):
            for tick in range(lo, hi+1, step):
                x = position(j, tick)
                if not i:
                    text(x, y-12, str(tick), 15, MUTED, anchor="middle")
                line(x, y, x, y+171, "#647b88" if tick == 0 else "#dce5ea", 1.5 if tick == 0 else 1)
            for k, (budget, estimate, first, second) in enumerate(observed[panel, control]):
                cy = y+25+k*56
                if j == 0:
                    text(237, cy+8, cap(budget), 17, anchor="end")
                msg = (f"{LABELS[panel]} at {cap(budget)} vs. {NAMES[control]}. "
                       f"Difference {delta(estimate)} pp. Root {ci(first)}. Component {ci(second)}.")
                svg.append(f'<g><title>{escape(msg)}</title>')
                whisker(j, first, cy, PRIMARY_CI, 4)
                whisker(j, second, cy+12, SECONDARY_CI, 2.5)
                if estimate is not None:
                    dot(position(j, 100*estimate), cy)
                text(x0[j]+width+82, cy+8, delta(estimate), 18, weight=700, anchor="end")
                svg.append('</g>')
    line(36, 780, 1244, 780, INK, 1.4)
    text(36, 813, "Each resample recomputes the permitted integer FP count and score rank. "
         "Intervals are descriptive and unadjusted.", 16, MUTED)
    text(36, 841, "The RAG panels reuse the same roots. The companion tables report usable draws, "
         "tie interpolation and fixed cutoffs.", 16, MUTED)
    svg.extend(["</g>", "</svg>"])
    buf = ("\n".join(svg)+"\n").encode("utf8")
    ET.fromstring(buf)
    return buf


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    after_assessment()
    result = render(signed(VALIDATION))
    if args.check or CHART.exists():
        check(CHART.read_bytes() == result, "Figure drift")
    else:
        atomic(CHART, result)
    print("paired figure", sha_path(CHART))
