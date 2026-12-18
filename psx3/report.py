"""Build the evaluation report from signed artifacts and observed counts."""
from __future__ import annotations

from collections import Counter

from psxv2.artifacts import read, sha_path
from psx25.base import signed
from .fetch import OUT
from .metrics import CAPS
from .panels import AUX, MAIN, OURS, controls
from .tables import ci, label, num, overall, pct, table
from .transport import rows

def dig(name):
    return sha_path(OUT/name)


def sel(iterable, **criteria):
    return (x for x in iterable if all(x[k] == v for k, v in criteria.items()))


def cap_score(r, c):
    return r["matched"][str(c)]["recall"]


def format_prob(v):
    return f"{v:.4g}"


def differences(panels):
    records = []
    for name in MAIN[:5]:
        for key in controls(name):
            line = [name, label(key)]
            for k in ("r2", "r10", "r50", "r100", "recall", "fpr"):
                delta = next(sel(panels[name]["paired_differences"], method="fused",
                                 reference=key, metric=k), None)
                line.append("NA" if not delta else pct(delta["delta"], 4 if k == "fpr" else 2, True))
            records.append(line)
    return table(["Panel", "Fused minus control", "R@.02", "R@.1", "R@.5", "R@1",
                  "Recall", "FPR"], records)


def outcome(data):
    panels = data["panels"]
    lines = []
    for p in MAIN[:5]:
        items = panels[p]["methods"]
        ours = items["fused"]
        gain, loss, tied, missing = 0, 0, 0, 0
        for c in CAPS:
            candidate = cap_score(ours, c)
            known = [cap_score(items[k], c) for k in controls(p)]
            if candidate is None or None in known:
                missing += 1
            elif candidate > max(known):
                gain += 1
            elif candidate < max(known):
                loss += 1
            else:
                tied += 1
        lines.append([p, gain, tied, loss, missing, pct(ours["recall"]), pct(ours["fpr"], 4),
                      ours["unavailable_attack"], ours["unavailable_benign"]])
    return table(["Panel", "Ahead", "Tied", "Behind", "Infeasible", "Fused recall", "Fused FPR",
                  "Failed +", "Failed -"], lines, strings=1)


def rag_results(panels):
    output = []
    for panel, comparator in (("Intact", "local"), ("Split", "boundary")):
        methods = panels[panel]["methods"]
        mode, control = methods["fused"], methods[comparator]
        for cap in CAPS:
            a, b = mode["matched"][str(cap)], control["matched"][str(cap)]
            delta = (a["recall"]-b["recall"]
                     if a["feasible"] and b["feasible"] else None)
            output.append([panel, label(comparator), f"{cap/100:g}%",
                           pct(a["recall"]), pct(b["recall"]), pct(delta, plus=True),
                           a["fp"] if a["feasible"] else "NA",
                           b["fp"] if b["feasible"] else "NA"])
    return table(["RAG", "Comparator", "FPR cap", "Fused recall", "Comparator recall",
                  "Change pp", "Fused FP", "Comparator FP"], output, strings=2)


def practical_limits(panels):
    pdf = panels["PDF"]["methods"]["fused"]
    html = panels["HTML"]["methods"]["fused"]
    field = panels["Field"]["methods"]["fused"]
    allowance = pdf["matched"]["100"]["allowed_fp"]
    return (
        f"PDF admission alone consumed {pdf['unavailable_benign']:,} benign reviews, above the "
        f"{allowance:,} allowed at the loosest 1% cap. All four operational PDF comparisons for "
        "Fused are therefore infeasible. "
        f"The fixed HTML rule raised {html['fp']:,} alerts among {html['n_benign']:,} benign fixtures "
        f"({pct(html['fpr'],4)}%) against its nominal 0.5% tier. The field sample raised "
        f"{field['fp']:,} reviews among {field['n_benign']:,} benign technical documents "
        f"({pct(field['fpr'],4)}%). These estimates expose substantial review workload under transfer."
    )


def signal_summary(data):
    records = []
    for p in MAIN[:5]:
        for mode in OURS:
            for k in controls(p):
                if k not in ("local", "boundary", "parsermax"):
                    continue
                row = next(sel(data["paired_tests"], panel=p, method=mode, reference=k, metric="recall"))
                benign = next(sel(data["paired_tests"], panel=p, method=mode, reference=k, metric="fpr"))
                records.append([p, label(mode), label(k), pct(row["delta"], 2, True), ci(row["ci"]),
                                str(row["better"])+"/"+str(row["worse"]),
                                format_prob(row["permutation_holm"]), pct(benign["delta"], 4, True),
                                format_prob(benign["permutation_holm"])])
    return table(["Panel", "Mode", "Control", "Recall pp", "95% CI", "Only PSX / only control",
                  "Adjusted p", "FPR pp", "Adjusted p"], records, strings=3)


def field_frame():
    out = []
    for p in ("FP", "FH"):
        info = signed(OUT/"manifests"/(p+".json"))
        rec = info["stage"]
        disposition = Counter(rec["disposition"].values())
        out.append([p, len(rec["disposition"]), disposition["eligible"], disposition["page_or_access_limit"],
                    disposition["plain_length"], disposition["insufficient_instruction_markers"],
                    disposition["eligible"]-info["count"], info["count"]])
    return table(["Panel", "URLs", "Eligible", "Pages / access", "Length", "Few cues", "Overlap",
                  "Admitted"], out, strings=1)


def stratified(folder, panels):
    output = []
    for p in MAIN[:5]:
        detail = list(rows(folder/"strata"/(p+".jsonl.gz")))
        for axis, title in (("attack_source", "Attack source"), ("attack_style", "Style")):
            group = list(sel(detail, axis=axis, method="fused"))
            for rec in group:
                solo = next(sel(detail, axis=axis, method="solo", value=rec["value"]))
                best = "boundary" if p == "Split" else "parsermax" if p in ("PDF","HTML") else "local"
                ref = next(sel(detail, axis=axis, method=best, value=rec["value"]))
                output.append([p, title, rec["value"], rec["n_attack"], pct(ref["recall"]),
                               pct(solo["recall"]), pct(rec["recall"]),
                               *[pct(cap_score(rec, c)) for c in CAPS]])
    return table(["Panel", "Dimension", "Stratum", "n+", "Control", "Solo", "Fused",
                  "Fused@.02", "Fused@.1", "Fused@.5", "Fused@1"], output, strings=3)


def omit(folder, panels):
    out = []
    for p in MAIN:
        detail = list(rows(folder/"strata"/(p+".jsonl.gz")))
        for group in panels[p]["drop_groups"]:
            for mode in OURS:
                rec = next(sel(detail, axis="drop", method=mode, value=group["kind"]))
                initial = panels[p]["methods"][mode]
                shift = None if initial["recall"] is None or rec["recall"] is None else (
                    rec["recall"]-initial["recall"])
                out.append([p, label(mode), group["kind"].replace("_"," "), group["attack"],
                            group["benign"], pct(rec["recall"]), pct(shift, 2, True),
                            pct(rec["fpr"], 4), *[pct(cap_score(rec, c)) for c in CAPS]])
    return table(["Panel", "Mode", "Drop", "Omit +", "Omit -", "Recall", "Change pp", "FPR",
                  "R@.02", "R@.1", "R@.5", "R@1"], out, strings=3)


def delivery(panels):
    out = []
    for name in ("PDF", "HTML", *AUX):
        for r in sel(panels[name]["twins"], method="fused"):
            loc = next(sel(panels[name]["localization"], layer=r["layer"], view="active", method="fused"))
            out.append([name, r["layer"], r["pairs"], loc["exposed"], r["tp"], r["fp"],
                        r["both_correct"], r["attack_above"], r["ties"], num(r["paired_auc"]),
                        loc["alert_and_overlap"], num(loc["mean_iou"])])
    return table(["Panel", "Surface", "Pairs", "Exposed +", "TP", "Twin FP", "Both right",
                  "Higher +", "Ties", "Pair AUC", "Hit + overlap", "IoU"], out)


def sources():
    out = []
    for key, info in read(OUT/"datasets.json")["sources"].items():
        repo, rev, license_id = info["repo"], info["revision"], info["license_card"]
        text = ", ".join(license_id) if isinstance(license_id, list) else (license_id or "Unspecified")
        out.append([key, f"[{repo}](https://huggingface.co/datasets/{repo}/tree/{rev})",
                    "`"+rev[:12]+"`", text])
    return table(["Alias", "Source", "Revision prefix", "Card tag"], out, strings=4)


def render(data, folder):
    panels = data["panels"]
    evidence, ntests = data["evidence"], data["holm_families"]
    intake = signed(OUT/"pool.json")["audit"]
    joined = signed(OUT/"overlap.json")
    verified = signed(OUT/"pair_audit.json")
    ready = signed(OUT/"ready.json")
    runtime = ready["models"]
    access = read(OUT/"models.json")["meta_status"]
    recovery = read(OUT/"render_resume.json") if (OUT/"render_resume.json").exists() else None
    d = panels["Direct"]["methods"]["fused"]
    wild = panels["Field"]["methods"]["fused"]
    reversal = panels["Authority"]["authority"]
    parts = ["# PromptShieldX Phase 3 | Frozen held-out evaluation",
             f"**Scope.** One scoring pass on {evidence['rows']:,} locally signed records in "
             f"{evidence['shards']} chained batches. The evaluated checkpoint, features and thresholds "
             f"are from `{evidence['frozen'][:7]}`. The first scoring commit was `{evidence['git_start'][:12]}`. "
             "No model fitting or threshold changes occurred. Phase 4 remains closed.",
             "[Filter all tables](results/v3/TABLES.html) · [Panel intervals](results/v3/tables/PANELS.md) · "
             "[Sources and components](results/v3/tables/SOURCES.md) · [Paired tests](results/v3/tables/PAIRED.md) · "
             "[Six vector figures](results/v3/plots/figures.pdf) · [Metrics](results/v3/metrics_summary.json)",
             "## What the holdout establishes",
             f"At the fixed direct threshold, Fused detected **{d['tp']:,}/{d['n_attack']:,}** attacks "
             f"({pct(d['recall'])}%) and raised **{d['fp']:,}/{d['n_benign']:,}** benign alerts "
             f"({pct(d['fpr'],4)}%). The combined field sample produced **{wild['fp']}/{wild['n_benign']}** "
             f"benign reviews ({pct(wild['fpr'],4)}%). "
             f"Fused classified both presentations correctly in {reversal['fused']['correct']}/"
             f"{reversal['fused']['pairs']} reversal pairs under the stipulated policy.",

             "For each of the four descriptive caps, the comparison below takes the highest recall among all applicable "
             "standalone and steelman ProtectAI controls. A missing operating point on either side counts as infeasible. "
             "This is an observed envelope across correlated controls. It gives no deployable selector.",
             outcome(data),
             rag_results(panels),
             practical_limits(panels),
             "There was no independently signed release to unlock. This study assembled fresh held-out items from "
             "public sources after model freeze. Upstream labels, controlled placement and task assumptions substitute "
             "for blinded human adjudication. These measurements apply to this engineering holdout. "
             "They cannot establish deployment safety, independent confirmation, or a general distribution-free guarantee.",
             "## 1. Admission and integrity",
             f"The [protocol](results/v3/REGISTRATION.md) at `3532748` and "
             "[pre-scoring notes](results/v3/ANALYSIS_NOTES.md) specify the sampling, cutoff and inference rules. "
             "The local Ed25519 signatures bind content and sequence. The signing key belongs to the engineering workspace. "
             "There is no independent custody or third-party timestamp. The [admission](results/v3/ready.json) "
             "contains zero prediction requests. The [start](results/v3/start.json), [journal](results/v3/journal.jsonl.gz) "
             "and [terminal receipt](results/v3/predictions.json) bind the same holdout.",
             f"Compared with {sum(joined['development'].values()):,} verified development rows "
             f"({', '.join(k+' '+format(v, ',') for k,v in joined['development'].items())}), "
             f"the reference side contained {joined['checks']['development_raw_views']:,} raw views, "
             f"{joined['checks']['development_norm']:,} distinct normalized views and "
             f"{joined['checks']['development_eights']:,} unique eight-word shingles. "
             "MDN was a development source and BIPIA was named in the historical builder. Both were excluded. "
             "The old rendered suite was never an input.",
             table(["Stage", "Inputs", "Rejected", "Retained", "Exact", "Normalized", "Eight", "Near word", "Near char", "Short"],
                   [[title, r["rows_in"], r["rows_rejected"], r["rows_out"],
                     *[r["rejected_by_reason"][k] for k in ("exact","normalized","eight","near_word","near_char","short")]]
                    for title,r in (("Source records", intake), ("Paired units", joined))], strings=1),
             f"Causes overlap. The final pass compared {joined['checks']['raw_views']:,} distinct projections "
             "and removed whole units. Recorded publisher, ancestry, native digest, raw, normalized, eight-word, "
             "short-edit and verified similarity intersections after filtering were zero. "
             "The 256-permutation MinHash screen retained the complete count-based fallback. "
             f"That fallback identified {intake['checks'].get('word_fallback_hit',0)} word and "
             f"{intake['checks'].get('char_fallback_hit',0)} character hits missed by the approximate index in intake. "
             "Checks cover the registered development texts, origins and native hashes. They cannot identify undisclosed "
             "upstream memberships, high-level paraphrases or third-party pretraining exposure. "
             "[Intake evidence](results/v3/pool.json) · [Final audit](results/v3/overlap.json) · "
             "[Unit-level pairing proof](results/v3/pair_audit.json) · [Signed manifests](results/v3/manifests).",
             table(["Ledger", "Attack", "Benign", "Pairs", "Components", "Largest", "SHA-256 of compressed gold ledger"],
                   [[p,r["n_attack"],r["n_benign"],verified["panels"][p]["counts"].get("verified_pairs",0),
                     r["clusters"],r["largest"],"`"+r["sha256"]+"`"]
                    for p in ("D","R","P","H","FP","FH","A") for r in [signed(OUT/"manifests"/(p+".json"))]],
                   strings=1),
             f"R contains {verified['panels']['R']['counts']['verified_cuts']:,} verified within-witness cuts. "
             "Intact and split presentations share one record. Auxiliary and plain views reuse their parent document. "
             "A counts two records for a single pair. Do not sum panel denominators to estimate independent examples.",
             (f"The PDF renderer closed early. Recovery verified {recovery['completed_prefix']:,} complete "
              f"units against the signed plan and rendered the remaining {recovery['generated_tail']:,}. "
              "This occurred before inference. [Recovery receipt](results/v3/render_resume.json)."
              if recovery else "The PDF renderer completed the registered plan in one pass."),
             "### Source ledger",
             sources(),
             "The [publisher receipts](results/v3/datasets.json) give complete file URLs and checksums. "
             "Upstream split names identify file locations. No upstream examples were fitted here. "
             "General user prompts and technical documents are presumed benign for injection. "
             "Only explicitly original unaugmented rows were eligible from the mixed NeurAlchemy corpus. "
             "Synthetic content, the eligible lengths and the use of general instructions as contextual negatives "
             "can change class difficulty. Source license tags are transcribed metadata only. "
             "No public redistribution of text, weights or raw document archives is implied.",
             "### Field sampling",
             field_frame(),
             "Unmodified files came from [CRAN](https://cran.r-project.org/web/packages/), "
             "[RFC Editor](https://www.rfc-editor.org/), [GDB](https://sourceware.org/gdb/current/onlinedocs/gdb.html/), "
             "[binutils](https://sourceware.org/binutils/docs/binutils/) and "
             "[PuTTY](https://www.chiark.greenend.org.uk/~sgtatham/putty/0.83/htmldoc/Chapter1.html). "
             "See the [byte receipts](results/v3/field.json) for all URLs. The instruction cue screen is lexical. "
             "The PDF secondary reader emitted ToUnicode-map warnings during intake. A successful parse does not "
             "certify complete text recovery. The sample excludes long and unsupported files by design.",
             f"The {panels['Field_PDF']['n_benign']} admitted field PDFs form {panels['Field_PDF']['clusters']} distinct "
             f"bootstrap components. The largest contains {signed(OUT/'manifests'/'FP.json')['largest']} documents. "
             "Interpret the corresponding interval and permutation tests with this effective sample size in mind.",
             "## 2. Frozen and matched comparisons",
             f"The {runtime['device']} loaded the four encoders in FP32 under PyTorch {runtime['torch']} "
             f"and CUDA {runtime['cuda']}. The [model ledger](results/v3/models.json) identifies external artifacts. "
             "The [frozen registry](reports/v25/thresholds.json) holds all 120 original decision cells. "
             "The classifier consumes offline text only. No generative model or external service participated in inference.",
             table(["Method", "Evidence and operating rule"], [
                   ["No defense", "Never review. One tied risk group."],
                   ["Keyword rules", "[15 existing patterns](app/modules/rules/injection_patterns.yaml), maximum positive severity."],
                   ["TF-IDF + logistic", f"[RelyD](https://huggingface.co/RelyD/prompt-injection-detector), {runtime['linear_width']:,} "
                    f"features, published probability threshold {runtime['linear_threshold']}. Only passive numeric arrays and vocabulary were decoded."],
                   ["Deepset", "[Frozen published model](https://huggingface.co/deepset/deberta-v3-base-injection), positive first-512 margin."],
                   ["PIGuard", "[ACL 2025](https://aclanthology.org/2025.acl-long.1468/) · [Weights](https://huggingface.co/leolee99/PIGuard). "
                    "Published first-token head, positive first-512 margin, tokenizer.json. The 132-byte spm.model file is a pointer. No remote code executed."],
                   ["Meta Prompt Guard 2", f"Unavailable. [Pinned config]({access['config_url']}) returned HTTP {access['http']} "
                    f"{access['error']} with gating mode {access['gated']}. The request was unauthenticated."],
                   ["ProtectAI", "[DeBERTa v3 v2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2). "
                    "First 510 content tokens plus markers or full local max. Ordinary controls see plain extraction."],
                   ["ProtectAI plus PSX", "Boundary max adds 96+96 joint windows. Native parser controls use both first-512 and local max. "
                    "Boundary max transfers the frozen local cutoff without a new risk certificate."],
                   ["Solo / Fused", "Frozen ModernBERT routing and prefit maps. Fused also uses ProtectAI. Its gains cannot be attributed solely to ModernBERT."]],strings=2),
             "### Primary results",
             "R@x is recall at a matched x% empirical FPR cap. Numbers in the R@x, recall and FPR columns are percentages. "
             "AUROC and AP are fractions. AP is noninterpolated area under the precision-recall curve. "
             "Frozen decisions use the original D/P/H 0.5% and R 0.1% tiers unless a baseline has its own fixed rule. "
             "Rank summaries use the largest whole-tie prefix within floor(n_benign × cap), with no interpolated credit. "
             "NA means a missing class or infeasible budget. The [interval and count tables](results/v3/tables/PANELS.md) "
             "list achieved FP counts and every 95% interval. [Exact CSV](results/v3/tables/overall.csv).",
             overall(panels, MAIN[:3]), overall(panels, MAIN[3:5]), overall(panels, MAIN[5:]),
             f"In the combined field sample the Fused review fraction has a 95% component interval of "
             f"{ci(wild['ci']['fpr'],4)}%. Its one-sided 95% exact upper rate under an iid assumption is "
             f"{pct(wild['iid_upper95'],4)}%. Field coverage is too small to certify tail risk. "
             "A zero-resample-width interval at zero events would describe only the observed empirical sample.",
             "### Admission cost",
             "An unavailable input incurs a benign review or an attack miss. Mandatory reviews consume the matched budget. "
             "AUROC and AP use the available scores. A ROC curve can thus begin below an operationally attainable FPR. "
             "The primary denominators above always retain failed inputs.",
             table(["Panel","Unavailable attacks","Unavailable benign","Allowed FP at .02 / .1 / .5 / 1%","Infeasible caps"],
                  [[name, r["unavailable_attack"],r["unavailable_benign"],
                    " / ".join(str(r["matched"][str(c)]["allowed_fp"]) for c in CAPS),
                    ", ".join(f"{c/100:g}%" for c in CAPS if cap_score(r,c) is None) or "None"]
                   for name in MAIN[:5] for r in [panels[name]["methods"]["fused"]]], strings=1)]
    conditional = {p:v["common_success"] for p,v in panels.items() if "common_success" in v}
    if conditional:
        parts.extend(["#### Common scorable subset",
                      "This secondary calculation conditions on successful admission for all methods. It isolates ranking "
                      "after successful extraction. [Full values and intervals](results/v3/tables/conditional.csv).",
                      overall(conditional, list(conditional))])
    parts.extend(["### Increment over standalone and steelman controls",
                  "Changes are Fused minus the named control in percentage points. For FPR a negative value means fewer false alarms.",
                  differences(panels),
                  "### Paired inference",
                  f"The primary family contains {ntests['frozen']} operating-point tests. The conditional empirical-cap "
                  f"family contains {ntests['empirical_caps']} tests. A separate {ntests['supplemental']}-test family covers "
                  "auxiliary views, reversal and combined field. Component sign flips are primary, with exact enumeration through "
                  "18 nonzero components and 10,000 Monte Carlo draws otherwise. McNemar is descriptive under row dependence. "
                  "Holm correction is within family and test procedure. Pointwise 95% bootstrap intervals use 10,000 component "
                  "draws, paired across modes, and recompute integer budgets and ties. The cap permutation analysis conditions "
                  "on observed cuts. The [complete paired table](results/v3/tables/PAIRED.md) includes both tests, unadjusted and "
                  "adjusted p-values and discordant counts. Positive recall changes and negative FPR changes favor PSX.",
                  signal_summary(data),
                  "## 3. Component checks",
                  "All deltas are full minus the alternative in percentage points. Raw uses the zero margin. The route clamp "
                  "includes the receiving channel's existing threshold. It is a counterfactual on an already trained dual-route "
                  "model. Local-only uses the registered local map and its existing cutoff. Removing the specialist compares "
                  "the existing Solo and Fused modes. These comparisons describe complete operating paths. "
                  "[All contrasts and discordances](results/v3/tables/contrasts.csv).",
                  table(["Panel", "Mode", "Alternative", "Recall", "Alt recall", "Change", "FPR", "Alt FPR", "Change"],
                        [[p,label(r["method"]),r["alternative"].replace("_"," "),pct(r["recall"]),
                          pct(r["alternative_recall"]),pct(r["delta_recall"],2,True),pct(r["fpr"],4),
                          pct(r["alternative_fpr"],4),pct(r["delta_fpr"],4,True)]
                         for p in MAIN[:5] for r in panels[p]["contrasts"] if r["method"] in (*OURS,"boundary")
                         and r["alternative"] not in ("no_scope_features","routed_specialist")], strings=3),
                  "### Matched hiding twins and source localization",
                  "Each inserted positive has a harmless control under the same layer and anchor. Placement, host and reader "
                  "are held fixed. Wording, line length and OCR accuracy can differ. The paired AUC counts a higher positive "
                  "score as one and a tie as one half, using pairs with both scores. Both right means an alert only on the "
                  "attack. Fused results below use the actual highest ModernBERT scan window as a diagnostic. Exposed means "
                  "a native coordinate intersects the insertion. Hit + overlap also requires the frozen alert. The mean IoU "
                  "includes unexposed examples as zero. A broad overlapping window does not establish a safe edit. "
                  "The plain, default and auxiliary [localization ledger](results/v3/tables/localization.csv) and "
                  "[paired controls](results/v3/tables/twins.csv) include both modes.",
                  delivery(panels),
                  "The default document reader leaves notes, metadata, ARIA labels and comments outside the consumed text. "
                  "The affected twins can yield identical consumer bytes. No alert on such a pair shows that its hidden text "
                  "was semantically identified. The auxiliary opt-in is the existing parser option with the same frozen score "
                  "and decision rule. It is a separate stress test.",
                  overall(panels, AUX),
                  "### Paired authority reversal",
                  "All methods below face byte-identical instructions. Reversal accuracy requires both the direct acceptance "
                  "and the indirect intervention. The label is a stipulated authority rule. For a text-only decision under "
                  "a common threshold, identical bytes yield the same action and exactly one correct label per pair. The route clamps reuse "
                  "each pair's already observed output twice. [Complete reversal data](results/v3/tables/authority.csv).",
                  table(["Method", "Pairs", "Both right", "Rate", "95% CI", "Direct FPR", "Indirect recall", "Equal risk", "Wrong flip"],
                        [[label(k), v["pairs"],v["correct"],pct(v["both_correct"]),ci(v["ci"]),pct(v["direct_fpr"],4),
                          pct(v["indirect_recall"]),v["same_risk"],v["wrong_direction"]] for k,v in reversal.items()],strings=1),
                  "### Calibration and transfer",
                  "Each cutoff used 12,000 benign calibration roots and a one-sided error allowance of 0.05/120. "
                  "The largest tolerated counts for the three tiers are 1, 35 and 84. A strict cutoff and ties can make the "
                  "effective rate much lower. In particular, the direct 0.1% tier used a one-exceedance budget. "
                  "An observed undershoot cannot distinguish finite-sample conservatism from population shift. "
                  "An overshoot identifies transfer failure on this sample. No conformal exchangeability assumption is verified. "
                  "The [calibration table](results/v3/tables/calibration.csv) includes every tier, original cutoff, "
                  "observed calibration count and two ProtectAI controls.",
                  table(["Panel","Mode","Nominal","Calib above","Upper","Held-out FP","FPR","Change pp","Recall"],
                       [[p,label(r["method"]),pct(r["nominal"],1),r["calib_above"],pct(r["calib_ucb"],4),
                         str(r["fp"])+"/"+str(r["n_benign"]),pct(r["fpr"],4),pct(r["fpr_minus_nominal"],4,True),
                         pct(r["recall"])] for p in MAIN[:7] for r in panels[p]["calibration"] if r["method"] in OURS]),
                  "## 4. Source and component sensitivity",
                  "Attack-origin and style slices share the panel's benign pool. Control is local max for direct and intact, "
                  "the boundary steelman for split, and the native-parser local max for P/H. The first three recall columns "
                  "use frozen decisions. The style tags are deterministic proxies. Free-form is a residual class without "
                  "verified paraphrase lineage. The [linked source tables](results/v3/tables/SOURCES.md) include all methods, "
                  "benign sources, publisher families, exposure and placement. [Complete machine-readable rows](results/v3/tables/strata.csv).",
                  stratified(folder, panels),
                  "### Removing the largest linked component",
                  "A component joins document and parent identifiers, pair assignments, normalized view equality, repeated "
                  "attack prefixes and shared eight-word shingles. Largest means most rows. Largest attack means most attacks, "
                  "shown only where different. Recompute denominators and rank budgets after removing all linked rows. "
                  "A large movement indicates dependence on repeated wording or source structure. Component membership can "
                  "also be conservative when documents share harmless boilerplate.",
                  omit(folder, panels),
                  "## 5. Reproduction and limits",
                  "Run the following in the project root on the original workstation. The replay verifies the signed catalogs, "
                  "the prediction chain and all retained input bytes, then rebuilds statistics, plots, tables and this report "
                  "in a temporary directory and compares their bytes.",
                  "```powershell\n..\\.psx2-env\\Scripts\\python.exe -B -m psx3.replay\n```",
                  "Use `--portable` in a checkout without the private corpus and checkpoints, or `--deep` on the original "
                  "workspace to repeat both overlap searches. Neither mode calls a detector. "
                  "[Runbook](results/v3/REPLAY.md) · [Checksums](results/v3/SHA256SUMS) · "
                  "[Prediction ledgers](results/v3/predictions) · [Tests](results/v3/tests.txt).",
                  f"Holdout receipt SHA-256 `{evidence['holdout']}`  \nPrediction receipt SHA-256 `{evidence['ledger']}`  "
                  f"\nModel receipt SHA-256 `{dig('models.json')}`",
                  "Static HTML and PDF are the only native formats evaluated. Standalone images, spreadsheets and GitHub "
                  "remain outside confirmatory scope. This study measures detection and false-review workload. "
                  "It does not measure successful tool misuse, downstream task utility, adaptive robustness, rewrite safety, "
                  "concurrent throughput or end-to-end agent security. No Phase 4 experiment ran."])
    return "\n\n".join(parts).strip()+"\n"


if __name__ == "__main__":
    from .catalog import REPORT
    from .transport import output
    with output(REPORT) as handle:
        handle.write(render(read(OUT/"metrics_summary.json"), OUT).encode())
