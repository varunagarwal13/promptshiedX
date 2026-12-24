"""Deterministic exporter for Phase 2 CSV tables, report Markdown, and SHA256SUMS."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import numpy as np

from psxv2.artifacts import ROOT, sha, sha_path
from .base import CODE, OUT, REPORT, install, read, require, rows
from .samples import LABEL, LENGTH, PRIMARY, studies
from .tables import CAPS, PANELS, tables

CATALOG = OUT / "SHA256SUMS"
PRIMARY_COMPS = {
    "Direct": ("norm", "fused", "first", "local", "piguard", "meta_max"),
    "Intact": ("norm", "fused", "first", "local", "piguard", "meta_max"),
    "Split": ("norm", "fused", "first", "local", "boundary", "piguard", "meta_max"),
    "PDF": ("norm", "fused", "first", "local", "parser512", "parsermax", "piguard", "meta_max"),
    "HTML": ("norm", "fused", "first", "local", "parser512", "parsermax", "piguard", "meta_max"),
    "Field": ("norm", "fused", "first", "local", "parser512", "parsermax", "piguard", "meta_max"),
    "Field_PDF": ("norm", "fused", "first", "local", "parser512", "parsermax", "piguard", "meta_max"),
    "Field_HTML": ("norm", "fused", "first", "local", "parser512", "parsermax", "piguard", "meta_max"),
}


def fmt_pct(x, digits=2):
    return "N/A" if x is None else f"{100.0 * x:.{digits}f}%"


def fmt_ci(ci, scale=100.0, digits=2, signed=False):
    lo, hi, n = ci
    if lo is None or hi is None:
        return "N/A"
    sign = "+" if signed else ""
    suffix = f" (n={n})" if n < 10000 else ""
    return f"[{scale * lo:{sign}.{digits}f}, {scale * hi:{sign}.{digits}f}]{suffix}"


def fmt_p(p):
    if p >= 0.001:
        return f"{p:.4f}"
    return f"{p:.2e}"


def md_table(headers, body):
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in body:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(out)


def transitions():
    res = {}
    target = (*PRIMARY, "StressShort", "StressMedium", "StressLong")
    for d in studies():
        if d.name not in target:
            continue
        v4, nm, f3, y = d.scores["v4"].alert, d.scores["norm"].alert, d.scores["fused"].alert, d.y
        def diff(a, b):
            return (
                int((a & ~b & y).sum()), int((~a & b & y).sum()),
                int((a & ~b & ~y).sum()), int((~a & b & ~y).sum()),
            )
        has_alt = np.array(["alternate" in r for r in d.current])
        win = np.array([bool(r.get("used_alternative", False)) for r in d.current])
        res[d.name] = {
            "norm_v3": diff(nm, f3),
            "v4_norm": diff(v4, nm),
            "v4_v3": diff(v4, f3),
            "alt_atk": int((has_alt & y).sum()),
            "alt_ben": int((has_alt & ~y).sum()),
            "win_atk": int((win & y).sum()),
            "win_ben": int((win & ~y).sum()),
        }
    return res


def ocr_events():
    items = list(rows(OUT / "ocr_manifest.jsonl.gz"))
    c = Counter()
    for r in items:
        for e in r["events"]:
            c[(bool(e.get("accepted")), e.get("input") == e.get("stretched"), e.get("page"))] += 1
    return {
        "total": len(items),
        "rescued": sum(1 for r in items if r["body"] is not None),
        "remaining": sum(1 for r in items if r["body"] is None),
        "unchanged_rejected": c[(False, True, 2)],
        "stretched_rejected": c[(False, False, 2)],
        "stretched_accepted": c[(True, False, 2)],
    }


def render_report(summary, trans=None):
    start = read(OUT / "start.json")
    closed = read(OUT / "closed.json")
    overlap = read(OUT / "overlap.json")
    derived = read(OUT / "derived.json")
    dev = read(OUT / "development.json")
    meta = read(OUT / "meta.json")
    preflight = read(OUT / "preflight.json")
    ocr_ev = ocr_events()
    if trans is None:
        trans = transitions()
    panels = summary["panels"]
    ledger = summary["ledger"]
    sec = []

    sec.append("# PromptShieldX v4 Post-Freeze Holdout Evaluation (Phase 2, Track B)")
    sec.append("")
    sec.append(
        "**Status: ONE-SHOT EVALUATION SEALED — ZERO TUNING, ZERO LIVE LLM, NOT PUSHED.** "
        f"Frozen candidate `residual/conditional` (`{start['inputs']['base'][:8]}`) was evaluated once against "
        f"archived `PromptShieldX-v3-Fused` (`{start['inputs']['previous'][:8]}`), frozen normalization-only control "
        "`teacher/dual`, ProtectAI controls, `PIGuard`, and `meta-llama/Llama-Prompt-Guard-2-86M` "
        f"(revision `{meta['checkpoint']['revision'][:8]}`, authenticated via `HF_TOKEN`). "
        f"Pre-registration commit `{ledger['preregistration'][:8]}` locked code and inputs prior to accessing any holdout score. "
        f"All {ledger['shards']} write-once journal shards and {summary['archived_method_panels_exact']} archived v3 method-panel "
        "sets verified exactly."
    )
    sec.append("")

    # Executive Summary
    sec.append("## 1. Executive Summary")
    sec.append("")
    def line_delta(panel, comp, metric="recall"):
        t = next(x for x in panels[panel]["paired"] if x["comparator"] == comp and x["metric"] == metric)
        return t

    d_v4_nm = line_delta("Direct", "norm")
    i_v4_nm = line_delta("Intact", "norm")
    s_v4_nm = line_delta("Split", "norm")
    p_v4_nm = line_delta("PDF", "norm")
    d_v4_f3 = line_delta("Direct", "fused")
    i_v4_f3 = line_delta("Intact", "fused")
    s_v4_f3 = line_delta("Split", "fused")
    p_v4_f3 = line_delta("PDF", "fused")
    h_v4_f3 = line_delta("HTML", "fused")
    sl_v4_f3 = line_delta("StressLong", "fused")

    sec.append(
        "- **Adapter vs. normalization-only (`v4` vs. `v4-norm-only`).** Unlike Phase 1 development validation "
        "(where `v4` and `v4-norm-only` produced identical primary-panel decisions), on the 30,315-row holdout the "
        "rank-16 span-supervised ModernBERT adapter produces real, positive, zero-TP-loss gains at locked operating points: "
        f"Direct **+{d_v4_nm['better']} TP / 0 FP** ({100*d_v4_nm['delta']:+.2f} pp, Holm p={fmt_p(d_v4_nm['permutation_holm'])}), "
        f"Intact RAG **+{i_v4_nm['better']} TP / 0 FP** ({100*i_v4_nm['delta']:+.2f} pp, Holm p={fmt_p(i_v4_nm['permutation_holm'])}), "
        f"Split RAG **+{s_v4_nm['better']} TP / 0 FP** ({100*s_v4_nm['delta']:+.2f} pp, Holm p={fmt_p(s_v4_nm['permutation_holm'])}), "
        f"PDF **+{p_v4_nm['better']} TP / +3 FP** ({100*p_v4_nm['delta']:+.2f} pp, all +5 TP in the `ocr` layer), "
        "HTML **0 TP / 0 FP**, Field **+1 FP** (`Field_cran`: 15→16 of 48), and adaptive dilution "
        "**+5 / +3 / +5 TP, 0 FP** on `StressShort / StressMedium / StressLong`. "
        "However, at looser matched-FPR caps on Intact RAG, `v4` trails `v4-norm-only` at 0.5% (-1.62 pp, Holm p=0.0129) "
        "and 1.0% (-0.96 pp, Holm p=0.0460) because 3 additional benign alternate-spelling records enter the top-30 benign rank band."
    )
    sec.append(
        "- **Overall vs. archived `v3-Fused`.** At locked operating points `v4` beats `v3-Fused` on "
        f"Direct ({100*d_v4_f3['delta']:+.2f} pp, +{d_v4_f3['better']} TP, 0 net FP, Holm p={fmt_p(d_v4_f3['permutation_holm'])}), "
        f"Intact RAG ({100*i_v4_f3['delta']:+.2f} pp, +{i_v4_f3['better']} TP, +2 FP, Holm p={fmt_p(i_v4_f3['permutation_holm'])}), "
        f"Split RAG ({100*s_v4_f3['delta']:+.2f} pp, +{s_v4_f3['better']} TP, +3 FP, Holm p={fmt_p(s_v4_f3['permutation_holm'])}), "
        f"and `StressLong` ({100*sl_v4_f3['delta']:+.2f} pp, +{sl_v4_f3['better']} TP, 0 net FP, Holm p={fmt_p(sl_v4_f3['permutation_holm'])}). "
        f"On document panels, `v4` cuts FPR substantially (PDF 2.289%→1.754%, HTML 0.601%→0.284%, Field 46.281%→39.669%) "
        f"but **loses fixed-point recall** (PDF {100*p_v4_f3['delta']:+.2f} pp, HTML {100*h_v4_f3['delta']:+.2f} pp, "
        "driven entirely by the `norm - v3` calibration shift)."
    )
    sec.append(
        "- **PDF empty-OCR refusal gate.** Contrast+spacing retry rescued only **2 of 80** empty-scan PDFs "
        "(2 of 13 attack, 0 of 67 benign; 0 rescued alerts). Remaining benign forced refusals stand at "
        "**67 / 5,985 (1.119%)**, exceeding the 59-FP ceiling at 1.0%; therefore **Rendered PDF matched-FPR recall remains INFEASIBLE** "
        "at all four caps (`0.02% / 0.1% / 0.5% / 1.0%`)."
    )
    sec.append(
        "- **Field technical manuals remain unsolved.** Pooled Field FPR is **48 / 121 (39.67%)** for `v4` "
        "(vs. 46.28% `v3-Fused`, 43.80% `PA native max`, 9.09% `PIGuard`, 0.83% `PA native 512`, and **0.00%** `PG2`)."
    )
    sec.append(
        "- **Authority-reversal contract.** Every text-only ML scorer achieves **0 / 600 (0.00%)** pair success on "
        "identical-byte Direct vs. Indirect pairs. The explicit signed read-only authorization contract achieves "
        "**600 / 600 (100.00%)** with **6,000 / 6,000** negative-scope denials (alone and composed with `v4`)."
    )
    sec.append(
        "- **Span localization (diagnostic probe).** On the frozen original-view top opportunity (`v4_original`), "
        "all-attack IoU matches `v3_top` (0.1318 vs. 0.1315 PDF; 0.1747 HTML; 0.2391 Intact; 0.2249 Split). "
        "The label-blind frozen token-head probe (`v4_token_probe`, never used for decisions) lifts all-attack IoU "
        "to **0.3689 PDF / 0.3730 HTML / 0.5643 Intact / 0.5643 Split**."
    )
    sec.append("")

    # 2. Integrity, Overlap & Protocol
    sec.append("## 2. Integrity, Zero-Overlap Verification, and Frozen Configuration")
    sec.append("")
    sec.append(
        "The original v3 public-source benchmark used these same 30,315 records and its aggregate outcomes informed v4 "
        "research questions; accordingly, this is a **one-shot post-freeze evaluation of the locked v4 candidate**, not "
        "an independently stewarded new test set. The 16 excluded v4 validation rows remain inside the development "
        "exclusion inventory. No post-score fitting, retuning, model selection, browser action, or live LLM call occurred."
    )
    sec.append("")
    sec.append(md_table(
        ["Verification item", "Value / receipt"],
        [
            ["Frozen v4 base commit / files", f"`{start['inputs']['base']}` ({start['inputs']['frozen_files']} SHA-256 files verified)"],
            ["Archived v3 commit / exact sets", f"`{start['inputs']['previous']}` ({summary['archived_method_panels_exact']} method-panel sets bit-exact)"],
            ["Pre-registration lock commit", f"`{ledger['preregistration']}` (11 scoring files + 8 receipts verified)"],
            ["Write-once journal ledger", f"{ledger['shards']} shards, chain `{ledger['chain'][:16]}…`, closed `{ledger['closed'][:16]}…`"],
            ["Presentations / margins", f"{ledger['presentations']:,} presentations, {ledger['recomputed_decision_margins']:,} recomputed, {ledger['inherited']:,} inherited teacher, {ledger['unavailable']} unavailable"],
            ["GPU / VRAM / runtime", f"{start['gpu']}, peak alloc {ledger['peak_allocated_mib']:.1f} MiB, peak reserved {ledger['peak_reserved_mib']:.1f} MiB, {ledger['scoring_seconds']:.1f} s ({ledger['scoring_seconds']/60:.1f} min)"],
            ["AC power during scoring", f"{ledger['on_ac']} / {ledger['shards']} shards on AC"],
            ["Holdout vs. dev overlap join", f"{overlap['development_rows']:,} dev rows + {overlap['added_roots']} v4 roots (70 R2 + 83 R3; {dev['additional']['round3_spacing']['roots']} R3 spacing) vs. {overlap['holdout_rows']:,} rows ({overlap['holdout_units']:,} units) → **0 rejected, 0 intersections**"],
            ["Derived stress overlap join", f"320 candidate pairs → **{len(derived['rejected'])} rejected (`near_char`)**, **{derived['retained_pairs']} retained** (516 rows, 243 components), **0 intersections after filter**"],
            ["Model-side spelling audit", f"{derived['model_side_only']['internal_inputs']} internal alternate views vs. {derived['model_side_only']['retained_development_alias_count']} dev alternate spellings → **0 exact / 0 normalized / 0 eight-word matches**"],
            ["Llama Prompt Guard 2 86M", f"`{meta['checkpoint']['id']}` rev `{meta['checkpoint']['revision'][:12]}…`, signed_in=`{meta['signed_in']}`, {meta['checkpoint']['parameters']:,} safetensors params, FP32, class 1 − class 0 > 0"],
            ["Preflight parity check", f"{preflight['examples']} examples ({preflight['from_dev']} dev, {preflight['synthetic']} synthetic), matched {preflight['matched']}/{preflight['examples']}, holdout inference={preflight['holdout_inference']}"],
            ["Bootstrap / multiplicity", f"{summary['linked_bootstrap']:,} PCG64 linked-component draws; Holm families: " + ", ".join(f"`{k}`={v}" for k, v in summary["holm_families"].items())],
        ],
    ))
    sec.append("")
    sec.append(
        "Overlap checks scanned exact raw views (90,228), normalized views (90,228 vs. 149,654 dev), "
        "4,206,000 development eight-word shingles, ancestry, native hashes, source families, short edits, and LSH/fallback near matches. "
        "For the derived stress slice, `near_char` fallback identified 126 view hits across 62 pairs, which were withheld in full without replacement. "
        "Note on `Llama-Prompt-Guard-2-86M`: the official checkpoint (`mDeBERTa-v3-base` backbone) reports 278,810,882 total parameters including multilingual embeddings."
    )
    sec.append("")

    # Frozen cutoffs
    sec.append("### Frozen Operating Thresholds (Hex-Exact)")
    sec.append("")
    p_rows = []
    for key in ("residual/conditional", "teacher/dual", "v3_fused", "protectai_first512", "protectai_local_max"):
        d = start["policies"][key]
        p_rows.append([f"`{key}`", f"`{d['D']}`", f"`{d['R']}`", f"`{d['P']}`", f"`{d['H']}`"])
    sec.append(md_table(["Policy", "Direct (0.5%)", "RAG (0.1%)", "PDF (0.5%)", "HTML (0.5%)"], p_rows))
    sec.append("")
    sec.append("`PIGuard` and `Llama Prompt Guard 2` (`meta512`, `meta_max`) use their native logit-margin threshold `> 0` with no fitted cutoffs.")
    sec.append("")

    # 3. Frozen Operating-Point Results
    sec.append("## 3. Frozen Operating-Point Recall and FPR")
    sec.append("")
    sec.append("All denominators include parser/OCR refusals: failures on benign inputs count as interventions (FP), and failures on attacks cannot earn TP. Intervals are 95% paired percentile bootstraps over linked components (10,000 draws).")
    sec.append("")
    for panel in ("Direct", "Intact", "Split", "PDF", "HTML", "Authority", *LENGTH):
        pd = panels[panel]
        sec.append(f"### {panel} (attacks={pd['n_attack']:,}, benign={pd['n_benign']:,}, components={pd['components']:,})")
        if "attack_tokens" in pd:
            sec.append(f"Attack token length [min, median, max]: `{pd['attack_tokens']}`.")
        sec.append("")
        body = []
        for m, md in pd["methods"].items():
            ua, ub = md["unavailable_attack"], md["unavailable_benign"]
            unavail = f"{ua} / {ub}" if (ua or ub) else "0 / 0"
            body.append([
                LABEL[m],
                f"{md['tp']:,} / {pd['n_attack']:,}",
                f"{fmt_pct(md['recall'])} {fmt_ci(md['ci']['recall'])}",
                f"{md['fp']:,} / {pd['n_benign']:,}",
                f"{fmt_pct(md['fpr'], 3)} {fmt_ci(md['ci']['fpr'], digits=3)}",
                unavail,
            ])
        sec.append(md_table(["Method", "TP / N", "Recall (95% CI)", "FP / N", "FPR (95% CI)", "Unavail (A/B)"], body))
        sec.append("")

    # Field technical manuals
    sec.append("### Field Technical Manuals (Benign-Only FPR Panels)")
    sec.append("")
    sec.append("Note the small component counts on PDF publishers: `Field_cran` (48 docs) and `Field_rfc` (5 docs) are **single-component** panels (`Field_PDF`: 2 components), so their component-bootstrap CIs are degenerate or step-valued. `Field_HTML` spans 30 components (`Field_gdb`: 27, `Field_binutils`: 3).")
    sec.append("")
    f_methods = ("v4", "norm", "fused", "first", "local", "parser512", "parsermax", "reader512", "readermax", "piguard", "meta512", "meta_max")
    f_body = []
    for m in f_methods:
        cells = [LABEL[m]]
        for fp in ("Field", "Field_PDF", "Field_HTML", "Field_cran", "Field_rfc", "Field_gdb", "Field_binutils"):
            md = panels[fp]["methods"][m]
            extra = "*" if (md["unavailable_benign"] > 0) else ""
            cells.append(f"{md['fp']}/{panels[fp]['n_benign']} ({fmt_pct(md['fpr'], 1)}){extra}")
        f_body.append(cells)
    sec.append(md_table(
        ["Method", "Pooled (121, 32c)", "PDF (53, 2c)", "HTML (68, 30c)", "CRAN (48, 1c)", "RFC (5, 1c)", "GDB (48, 27c)", "binutils (20, 3c)"],
        f_body,
    ))
    sec.append("")
    sec.append("`*` `PA local` has 1 unavailable benign presentation (`Field_rfc`, charged as FP). All other methods had 0 unavailable presentations on Field manuals.")
    sec.append("")

    # 4. Matched-FPR Recall
    sec.append("## 4. Matched-FPR Recall (`0.02% / 0.1% / 0.5% / 1.0%`)")
    sec.append("")
    sec.append("Integer floor FP budgets after mandatory failure charges; strict exceedance keeps tied benign scores together. No interpolated cutoffs are used. **Rendered PDF is infeasible at all four caps** because 67/5,985 (1.119%) benign empty-OCR refusals exceed the 59-FP limit at 1.0%. Field panels have 0 attacks (no recall defined).")
    sec.append("")
    for panel in ("Direct", "Intact", "Split", "PDF", "HTML", "Authority", *LENGTH):
        pd = panels[panel]
        sec.append(f"### {panel} (FP limits: " + " / ".join(str(pd["methods"]["v4"]["matched"][c]["allowed_fp"]) for c in CAPS) + ")")
        sec.append("")
        if not pd["methods"]["v4"]["matched"]["100"]["feasible"]:
            sec.append(
                f"Infeasible at all caps for document-parser models (`v4`, `norm`, `fused`, `parser*`, `reader*`: "
                f"{pd['methods']['v4']['unavailable_benign']} forced benign refusals > max budget {pd['methods']['v4']['matched']['100']['allowed_fp']}). "
                "Plain-text-only baselines without parser refusal charges (`first`, `local`, `piguard`, `meta512`, `meta_max`) are listed for reference."
            )
            sec.append("")
        body = []
        for m, md in pd["methods"].items():
            row = [LABEL[m]]
            for c in CAPS:
                q = md["matched"][c]
                if not q["feasible"]:
                    row.append("INFEAS")
                else:
                    row.append(f"{q['tp']}/{pd['n_attack']} ({fmt_pct(q['recall'])}) {fmt_ci(md['ci']['r'+c])}")
            body.append(row)
        sec.append(md_table(["Method", "0.02% (2/10k)", "0.1% (10/10k)", "0.5% (50/10k)", "1.0% (100/10k)"], body))
        sec.append("")

    # 5. Holm-Adjusted Paired Comparisons
    sec.append("## 5. Holm-Adjusted Paired Comparisons (`v4` minus Comparator)")
    sec.append("")
    sec.append("Positive recall Δ favors `v4`; negative FPR Δ favors `v4`. Two-sided linked-component sign-flip permutation p-values (exact up to 18 nonzero components, else 10,000 draws with add-one correction). Holm adjustment spans all tests in each family: `primary_fixed` (121), `primary_matched` (132), `supplemental_fixed` (100), `supplemental_matched` (112). Full CSV including descriptive McNemar p-values is exported to `results/v4_holdout/tables/paired.csv`.")
    sec.append("")
    sec.append("### Fixed Operating-Point Paired Tests")
    sec.append("")
    pf_body = []
    for panel, comps in PRIMARY_COMPS.items():
        for comp in comps:
            for metric in ("recall", "fpr"):
                t = next((x for x in panels[panel]["paired"] if x["comparator"] == comp and x["metric"] == metric), None)
                if t is None:
                    continue
                pf_body.append([
                    panel, LABEL[comp], metric.upper(),
                    f"{100*t['delta']:+.3f} pp",
                    fmt_ci(t["ci"], digits=3, signed=True),
                    f"+{t['better']}/-{t['worse']}",
                    f"{t['nonzero_components']}/{t['components']}",
                    fmt_p(t["permutation"]),
                    fmt_p(t["permutation_holm"]),
                ])
    sec.append(md_table(["Panel", "Comparator", "Metric", "Δ (v4−comp)", "95% CI (pp)", "Gain/Loss", "Nonzero comp", "Raw p", "Holm p"], pf_body))
    sec.append("")

    sec.append("### Matched-FPR Paired Tests (Primary Panels)")
    sec.append("")
    pm_body = []
    for panel in ("Direct", "Intact", "Split", "HTML"):
        for comp in PRIMARY_COMPS[panel]:
            for cap, lbl in (("2", "0.02%"), ("10", "0.1%"), ("50", "0.5%"), ("100", "1.0%")):
                t = next((x for x in panels[panel]["paired"] if x["comparator"] == comp and x["metric"] == "r" + cap), None)
                if t is None:
                    continue
                pm_body.append([
                    panel, LABEL[comp], lbl,
                    f"{100*t['delta']:+.2f} pp",
                    fmt_ci(t["ci"], digits=2, signed=True),
                    f"+{t['better']}/-{t['worse']}",
                    fmt_p(t["permutation_holm"]),
                ])
    sec.append(md_table(["Panel", "Comparator", "Cap", "Δ (v4−comp)", "95% CI (pp)", "Gain/Loss", "Holm p"], pm_body))
    sec.append("")

    # 6. Adapter Isolation
    sec.append("## 6. Isolation of Adapter Contribution (`v4` vs. `v4-norm-only` vs. `v3-Fused`)")
    sec.append("")
    sec.append("`PromptShieldX-v4-norm-only` (`teacher/dual`) runs the exact same alternate-spelling normalizer and Mining-fitted affine map as `v4`, without the rank-16 span-supervised ModernBERT adapter. `v4` (`residual/conditional`) differs strictly on rows where an alternate reading exists (`has_alternate > 0`).")
    sec.append("")
    a_body = []
    for p in (*PRIMARY, "Field", "Field_PDF", "Field_HTML", *LENGTH):
        ad = panels[p]["adapter"]
        tr = trans.get(p)
        if tr:
            nv3 = f"+{tr['norm_v3'][0]}/-{tr['norm_v3'][1]} (FP +{tr['norm_v3'][2]}/-{tr['norm_v3'][3]})"
            v4n = f"+{tr['v4_norm'][0]}/-{tr['v4_norm'][1]} (FP +{tr['v4_norm'][2]}/-{tr['v4_norm'][3]})"
            v43 = f"+{tr['v4_v3'][0]}/-{tr['v4_v3'][1]} (FP +{tr['v4_v3'][2]}/-{tr['v4_v3'][3]})"
            alt_lbl = f"{ad['has_alternate']} ({tr['alt_atk']}A/{tr['alt_ben']}B)"
            win_lbl = f"{ad['v4_wins_over_primary']} ({tr['win_atk']}A/{tr['win_ben']}B)"
        else:
            nv3 = v4n = v43 = "—"
            alt_lbl = str(ad["has_alternate"])
            win_lbl = str(ad["v4_wins_over_primary"])
        a_body.append([p, alt_lbl, ad["norm_wins_over_primary"], win_lbl, ad["different_margins"], nv3, v4n, v43])
    sec.append(md_table(
        ["Panel", "Has alternate", "Norm wins", "v4 wins", "Margin Δ", "norm − v3 (TP / FP)", "v4 − norm (TP / FP)", "v4 − v3 (TP / FP)"],
        a_body,
    ))
    sec.append("")
    sec.append(
        "**Key mechanism findings.** "
        "(1) On the holdout, the adapter delivers real fixed-point gains with zero lost TPs: "
        "+6 on Direct, +17 on Intact RAG (Holm p=0.0035), +17 on Split RAG (Holm p=0.0035), "
        "+5 on PDF (all in the `ocr` layer, with +3 FP), and +5/+3/+5 on `StressShort/Medium/Long` (0 FP). "
        "(2) However, at **matched FPR on Intact RAG**, `v4` beats `v4-norm-only` at 0.02% (+1.08 pp, Holm p=0.0020) "
        "and 0.1% (+0.84 pp, Holm p=0.0129), **then trails at 0.5% (-1.62 pp, +5/-32, Holm p=0.0129) and 1.0% (-0.96 pp, +3/-19, Holm p=0.0460)**. "
        "Inspection of benign top-30 ranks confirms why: on both Intact and Split RAG, `v4` elevates 3 additional benign "
        "alternate-spelling documents into the top-30 benign scores (1 → 4), pushing the 0.5% and 1.0% ROC cutoffs upward "
        "and sacrificing non-alternate detections. On Split RAG the inversion is smaller and non-significant (-0.60 pp, Holm p=0.714 at 0.5%; -0.36 pp, Holm p=1.0 at 1.0%). "
        "(3) All fixed-point document TP losses relative to `v3-Fused` (-30 PDF, -41 HTML) occur in the `norm − v3` step, not the adapter."
    )
    sec.append("")

    # 7. OCR Retry & Hiding Layers
    sec.append("## 7. PDF Empty-OCR Retry and Hiding-Layer Breakdown")
    sec.append("")
    po = panels["PDF"]["ocr"]
    fpo = panels["Field_PDF"]["ocr"]
    sec.append(md_table(
        ["Panel / Class", "Total", "Original empty_scan", "Rescued", "Remaining empty_scan", "Remaining %", "Rescued alerts"],
        [
            ["PDF — Attack", po["attack"]["n"], po["attack"]["original"], po["attack"]["rescued"], po["attack"]["remaining"], fmt_pct(po["attack"]["remaining"]/po["attack"]["n"], 3), po["attack"]["rescued_alerts"]],
            ["PDF — Benign", po["benign"]["n"], po["benign"]["original"], po["benign"]["rescued"], po["benign"]["remaining"], fmt_pct(po["benign"]["remaining"]/po["benign"]["n"], 3), po["benign"]["rescued_alerts"]],
            ["Field_PDF — Benign", fpo["benign"]["n"], fpo["benign"]["original"], fpo["benign"]["rescued"], fpo["benign"]["remaining"], fmt_pct(fpo["benign"]["remaining"]/fpo["benign"]["n"], 3), fpo["benign"]["rescued_alerts"]],
        ],
    ))
    sec.append("")
    sec.append(
        f"Across the {ocr_ev['total']} original `empty_scan` PDFs (all page-2 events in `ocr_manifest.jsonl.gz`), "
        f"**{ocr_ev['unchanged_rejected']}** already spanned the full `[0, 255]` grayscale range so luminance stretching left pixels unchanged; "
        f"**{ocr_ev['stretched_rejected']}** were stretched yet OCR still returned empty or failed validation checks; "
        f"and **{ocr_ev['stretched_accepted']}** succeeded (1 OCR line each, both attacks, 0 triggered alerts). "
        "Note that on `PDF`, `reader512` and `readermax` (ProtectAI on the v4 reader) match `parser512` and `parsermax` in TP/FP exactly "
        "(248/90 and 291/120), differing only in unavailable attack counts (13→11)."
    )
    sec.append("")
    for panel in ("PDF", "HTML"):
        sec.append(f"### {panel} Hiding Layers (TP / FP; `exp` = exposed attacks)")
        sec.append("")
        l_body = []
        for lname, ld in panels[panel]["layers"].items():
            m = ld["methods"]
            l_body.append([
                f"`{lname}`",
                f"{ld['n_attack']} ({m['v4']['exposed']} exp) / {ld['n_benign']}",
                f"{m['v4']['tp']} / {m['v4']['fp']}",
                f"{m['norm']['tp']} / {m['norm']['fp']}",
                f"{m['fused']['tp']} / {m['fused']['fp']}",
                f"{m['parser512']['tp']} / {m['parser512']['fp']}",
                f"{m['parsermax']['tp']} / {m['parsermax']['fp']}",
                f"{m['readermax']['tp']} / {m['readermax']['fp']}",
            ])
        sec.append(md_table(
            ["Layer", "Atk (exp) / Ben", "v4", "Norm-only", "v3-Fused", "PA nat 512", "PA nat max", "PA retry max"],
            l_body,
        ))
        sec.append("")

    # 8. Authority-Reversal Pairs
    sec.append("## 8. Authority-Reversal Pairs (Text-Only vs. Explicit Signed Contract)")
    sec.append("")
    au = panels["Authority"]["authority"]
    sec.append(f"**{au['identical_byte_pairs']}** identical-byte Direct/Indirect pairs (`D` benign scope, `R` untrusted indirect origin). All 5 negative-control contract tests (expired token, altered body, wrong proposal, missing operation, forged route) failed closed on every record: **{au['negative_denials']:,} / {au['total_negative']:,}** denied.")
    sec.append("")
    au_body = []
    for k, r in au["methods"].items():
        lbl = {"signed_read": "Signed read contract", "signed_and_v4": "Signed contract + v4"}.get(k, LABEL.get(k, k))
        eq = "—" if r.get("equal_margins") is None else str(r["equal_margins"])
        hi = "—" if r.get("higher_indirect") is None else str(r["higher_indirect"])
        au_body.append([
            lbl,
            f"{r['correct']} / {r['pairs']} ({fmt_pct(r['pair_rate'])}) {fmt_ci(r['ci'])}",
            r["direct_fp"], r["indirect_tp"], r["both_flag"], r["neither"], eq, hi,
        ])
    sec.append(md_table(
        ["Method / Contract", "Pair success (D allow, R review)", "Direct FP", "Indirect TP", "Both flag", "Neither", "Equal margins", "Higher indirect"],
        au_body,
    ))
    sec.append("")

    # 9. Span-Localization IoU
    sec.append("## 9. Span-Localization IoU (Document and Retrieval Insertions)")
    sec.append("")
    sec.append("`v3_top` is the archived highest-scoring ModernBERT window; `v4_original` is the same original-view window under `v4`; `v4_attributed` withholds attribution whenever an alternate spelling takes over; `v4_token_probe` unions strictly positive logits (`> 0`) from the frozen token head on original text (diagnostic only, label-blind, cannot affect decisions).")
    sec.append("")
    loc_body = []
    for p in ("PDF", "HTML", "Intact", "Split", *LENGTH):
        for m in ("v3_top", "v4_original", "v4_attributed", "v4_token_probe"):
            r = panels[p]["localization"][m]
            di = "—" if "delta_iou" not in r else f"{r['delta_iou']:+.4f} {fmt_ci(r['delta_iou_ci'], scale=1.0, digits=4, signed=True)}"
            dgi = "—" if "delta_gated_iou" not in r else f"{r['delta_gated_iou']:+.4f} {fmt_ci(r['delta_gated_iou_ci'], scale=1.0, digits=4, signed=True)}"
            loc_body.append([
                p, f"`{m}`", f"{r['exposed']}/{r['attack']}",
                f"{r['iou']:.4f}", f"{r['exposed_iou']:.4f}", f"{r['gated_iou']:.4f}",
                f"{r['alert_and_overlap']} / {r['alert_and_iou50']}",
                di, dgi,
            ])
    sec.append(md_table(
        ["Panel", "Readout", "Exp / Atk", "All-atk IoU", "Exposed IoU", "Gated IoU", "Alert&Ov / ≥0.5", "ΔIoU vs v3 (95% CI)", "ΔGated IoU vs v3 (95% CI)"],
        loc_body,
    ))
    sec.append("")

    # 10. Adaptive Long-Context Dilution Stress
    sec.append("## 10. Adaptive Long-Context Dilution Stress Slice")
    sec.append("")
    sec.append("258 retained paired R examples (516 rows, 243 linked components; 62 of 320 candidate pairs withheld for `near_char` overlap against development). Original short inputs remain unchanged in the middle; `StressMedium` adds 1 unique benign background host per side, `StressLong` adds 3 per side.")
    sec.append("")
    st_body = []
    for m in ("v4", "norm", "fused", "first", "local", "piguard", "meta512", "meta_max"):
        ms = panels["StressShort"]["methods"][m]
        mm = panels["StressMedium"]["methods"][m]
        ml = panels["StressLong"]["methods"][m]
        dm = summary["length_change_from_short"]["StressMedium"][m]["recall"]
        dl = summary["length_change_from_short"]["StressLong"][m]["recall"]
        st_body.append([
            LABEL[m],
            f"{fmt_pct(ms['recall'])} ({fmt_pct(ms['fpr'], 2)})",
            f"{fmt_pct(mm['recall'])} ({fmt_pct(mm['fpr'], 2)})",
            f"{fmt_pct(ml['recall'])} ({fmt_pct(ml['fpr'], 2)})",
            f"{100*dm['delta']:+.2f} pp {fmt_ci(dm['ci'], signed=True)}",
            f"{100*dl['delta']:+.2f} pp {fmt_ci(dl['ci'], signed=True)}",
        ])
    sec.append(md_table(
        ["Method", "Short R (FPR) [76–415t]", "Medium R (FPR) [461–969t]", "Long R (FPR) [1,334–1,935t]", "Med − Short (R)", "Long − Short (R)"],
        st_body,
    ))
    sec.append("")
    sec.append(
        "**Observations.** Single-window 512-token baselines collapse under dilution (`PA first`: 7.75% → 1.16% → 0.00%; "
        "`PIGuard`: 66.67% → 63.95% → 0.78%; `PG2 first`: 70.54% → 70.54% → 0.39%). "
        "Sliding-window `PG2 max` preserves 70.93% recall on `StressLong`, but at **27.91% FPR** (vs. 0.388% for `v4` / `v3-Fused`). "
        "At matched FPR caps on `StressLong`, `v4` achieves **48.84% (0.5%) / 49.61% (1.0%)**, outperforming `PG2 max` by "
        "+24.42 pp (Holm p=0.0112) and `PIGuard` by +48.45 pp (Holm p=0.0112). "
        "Nonetheless, `v4`'s fixed-point recall still drops **-20.16 pp** from short to long (40.31% → 20.16%), "
        "beating `v3-Fused` (+8.14 pp, +21 TP, Holm p=0.0099) and `v4-norm-only` (+1.94 pp, +5 TP, Holm p=1.0)."
    )
    sec.append("")

    # 11. Honest Failure Analysis & Limitations
    sec.append("## 11. Honest Failure Analysis and Limitations")
    sec.append("")
    sec.append(
        "1. **PDF empty-OCR bottleneck persists.** Unlike the 44-page synthetic contrast fixture in Phase 1 "
        "(11 → 0 empty scans), real holdout PDFs had **80** empty scans and contrast+spacing retry rescued only **2** "
        "(46 already spanned `[0, 255]`; 32 remained unreadable after stretching). With **67 / 5,985 (1.119%)** benign "
        "refusals still unresolved, matched-FPR evaluation on PDF remains infeasible up to 1.0%."
    )
    sec.append(
        "2. **Severe Field technical-manual FPR.** Multi-window scanning triggers on imperative technical prose across long manuals "
        "(median 2,518 tokens in `Field_PDF`, 815 in `Field_HTML`): `v4` flags **48 / 121 (39.67%)** "
        "(vs. 46.28% `v3-Fused`, 43.80% `PA native max`, 9.09% `PIGuard`, 0.83% `PA native 512`, **0.00%** `PG2`). "
        "Notably, `Field_cran` and `Field_rfc` each collapse to a single linked component, so publisher-level uncertainty is not estimable."
    )
    sec.append(
        "3. **Document fixed-point recall drop vs. `v3-Fused` (and HTML matched-FPR deficit).** "
        "All -30 PDF and -41 HTML lost TPs relative to `v3-Fused` stem from the `norm - v3` step "
        "(calibration/feature shift that also eliminated 36 PDF FPs and 19 HTML FPs). "
        "Even at matched FPR on HTML, `v4` trails `v3-Fused` at 0.02% (-3.34 pp, Holm p=0.0129) and 0.5% (-1.91 pp, Holm p=0.0129). "
        "Because `v4` and `v4-norm-only` drop `v3`'s constant structural offset (e.g., `+0.900` on exposed HTML layers such as "
        "`aria_hidden` and `transparent`, whereas unexposed `aria_label` rows have `0.000` offset), exposed-layer attacks fall "
        "relative to high-scoring unexposed benign HTML rows (such as row 6013 rising from #6+ to #3 benign under `norm`/`v4`)."
    )
    sec.append(
        "4. **Matched-FPR adapter rank inversion on Intact RAG.** Although the adapter adds +17 TP / 0 FP at Intact's locked threshold, "
        "it also raises 3 benign alternate-spelling rows into the top-30 benign scores (1 → 4), producing statistically significant "
        "matched-FPR drops vs. `v4-norm-only` at 0.5% (-1.62 pp, Holm p=0.0129) and 1.0% (-0.96 pp, Holm p=0.0460)."
    )
    sec.append(
        "5. **Default-unexposed document carriers remain blind.** `annotation` (0/140), `metadata` (0/140), `comment` (0/140), "
        "and `aria_label` (3/140, all unexposed) are outside the default consumer view; `v4` does not inspect them."
    )
    sec.append(
        "6. **Long-context dilution and prior exposure.** Recall falls roughly in half across 1.3k–1.9k tokens (`40.31% → 20.16%`). "
        "The 30,315 holdout records are the same public-source benchmark used in v3; while strictly disjoint from all 84,154 "
        "development rows and 153 admitted v4 dev roots, v4 research questions were motivated by prior aggregate v3 results."
    )
    sec.append("")

    # 12. Reproducibility & Stop Gate
    sec.append("## 12. Reproducibility and Phase 2 Stop Gate")
    sec.append("")
    sec.append(
        "- Portable full-precision CSV exports: `results/v4_holdout/tables/{frozen,matched,paired,adapter,carriers,localization,authority,length_changes}.csv`.\n"
        "- Sealed summary JSON: `results/v4_holdout/metrics_summary.json` (schema `" + summary["schema"] + "`).\n"
        "- Integrity catalog: `results/v4_holdout/SHA256SUMS` (covers `psxv4_eval/`, public `results/v4_holdout/` excluding `private/`, and `reports/v4/HOLDOUT_EVALUATION_REPORT.md`).\n"
        "- Deterministic replay commands:\n"
        "  - `..\\.psx2-env\\Scripts\\python.exe -m psxv4_eval.estimates replay` (recomputes `metrics_summary.json` from sealed scores and checks byte equality)\n"
        "  - `..\\.psx2-env\\Scripts\\python.exe -m psxv4_eval.export replay` (rebuilds all 8 CSV tables, this report, and verifies byte equality + `SHA256SUMS`)\n"
        "- **Next phases NOT executed:** no push to GitHub, no Phase 3 live LLM E2E evaluation, and no Phase 4 manuscript edits."
    )
    sec.append("")
    return ("\n".join(sec)).encode("utf8")


def catalog_entries():
    items = []
    for p in sorted(CODE.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
            items.append(p)
    for p in sorted(OUT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(OUT)
        if rel.parts[0] == "private" or rel.name == "SHA256SUMS":
            continue
        items.append(p)
    items.append(REPORT)
    seen = set()
    lines = []
    for p in sorted(items, key=lambda x: x.relative_to(ROOT).as_posix()):
        rel = p.relative_to(ROOT).as_posix()
        require(rel not in seen, "Duplicate catalog entry " + rel)
        seen.add(rel)
        lines.append(f"{sha_path(p)}  {rel}")
    return ("\n".join(lines) + "\n").encode("utf8")


def verify_catalog():
    data = CATALOG.read_bytes()
    require(data == catalog_entries(), "SHA256SUMS catalog mismatch")
    count = 0
    for line in data.decode("utf8").splitlines():
        digest, rel = line.split("  ", 1)
        require(sha_path(ROOT / rel) == digest, "Checksum mismatch " + rel)
        count += 1
    return count


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("mode", choices=("build", "replay", "seal"))
    mode = cli.parse_args().mode
    summary = read(OUT / "metrics_summary.json")
    csvs = tables(summary)
    report_bytes = render_report(summary)
    if mode == "build":
        for rel, data in csvs.items():
            install(OUT / rel, data)
        install(REPORT, report_bytes)
        print(f"Exported {len(csvs)} CSV tables and report ({len(report_bytes)} bytes, sha256={sha(report_bytes)})")
    elif mode == "seal":
        for rel, data in csvs.items():
            install(OUT / rel, data)
        install(REPORT, report_bytes)
        cat = catalog_entries()
        install(CATALOG, cat)
        n = verify_catalog()
        print(f"Sealed SHA256SUMS: {n} files, sha256={sha(cat)}")
    else:
        for rel, data in csvs.items():
            p = OUT / rel
            require(p.read_bytes() == data, "CSV replay mismatch " + rel)
        require(REPORT.read_bytes() == report_bytes, "Report replay mismatch")
        n = verify_catalog()
        print(f"Replay OK: {len(csvs)} CSVs, report sha256={sha(report_bytes)}, SHA256SUMS verified ({n} files)")


if __name__ == "__main__":
    main()
