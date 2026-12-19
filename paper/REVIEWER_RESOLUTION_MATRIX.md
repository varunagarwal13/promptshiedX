# PromptShieldX reviewer resolution matrix

Page numbers count PDF pages from the title page. The identifiers below follow the supplied decision letter. “Addressed” means the revision answers the concern within the measured scope. “Partial” identifies evidence still needed. All links refer to the [eight-page manuscript](PromptShieldX_v3_8page.pdf), [supplement](PromptShieldX_v3_supplement.pdf) or archived evidence.

## Review 1

| Item | Concern | Revision and location | Evidence and disposition |
|---|---|---|---|
| 1.1 | Novelty beyond combining existing defenses | §§I–III, V–VII, XI-C. Fig. 1 and supplementary ablation table. | **Addressed.** The contribution combines signed route selection, comparison of joint and isolated views, risk control on per-root layout maxima, and source-mapped paired diagnostics. Full versus local split recall is 39.68% versus 36.27% at 0.0167% FPR. Removing only the explicit delta yields 39.08%. The parser priors stayed fixed. [Component checks](../EVALUATION_REPORT.md#3-component-checks) |
| 1.2 | Disruption from whole-test false positives | Abstract, §§III-A, XI-A, XI-D–E, XII, XV. Table II. | **Addressed with residual risk.** Historical standalone inputs contributed 96.87% of loose alerts on benign text. Current Fused direct FPR is 5/6,000 and split FPR is 1/5,990. PDF incurs 137/5,985 interventions. Field workload reaches 56/121. The distributions differ. [Historical diagnostic](historical_excerpt.txt) · [Intervals](../results/v3/tables/PANELS.md) |
| 1.3 | Reuse of rendered validation fixtures | §§VII–VIII, XI-D, XIII–XIV. Table II and supplementary ledger. | **Addressed for post-freeze transfer.** New PDF and HTML ledgers contain 836/5,985 and 838/5,994 attack/benign records. The old validation suite was excluded. Local custody and proxy labels limit independent confirmation. [Admission](../EVALUATION_REPORT.md#1-admission-and-integrity) |
| 1.4 | Unequal false-positive operating points | §§IX–XI-B. Tables II–IV and Fig. 2. | **Addressed.** At 0.1% empirical FPR, intact recall is 47.64% versus 32.56% for local-max ProtectAI. Split recall is 44.28% versus 26.33% for the joint control and 27.83% for the prefix reader. At the tightest retrieval cap the paired bootstrap intervals cross zero. [Adjusted tests](../results/v3/tables/PAIRED.md) |
| 1.5 | Distributed instructions, adaptive behavior, tool effects and concurrency | §§VI-B, XI-C–G, XIV. Tables IV–VI, supplementary ablation and concurrency figure. | **Partial.** The paired split test retains within-witness cuts. Native parsing, frozen scoring and real generation completed 640 timed requests with zero errors. The authority controls measure attempts before denial. Adaptive adversarial success and a causal benefit of rewriting remain open. [Systems report](../E2E_ADAPTIVE_SYSTEMS_REPORT.md) |

## Review 2

The opening trade-off concern is reflected in the abstract and §XV. The paper reports the direct and retrieval denominators separately and calls out the field burden. The legacy pooled rate appears only in the historical diagnostic.

| Item | Concern | Revision and location | Evidence and disposition |
|---|---|---|---|
| 2.1 | Sample sizes and uncertainty | §§VIII, X–XI. Tables II–V. | **Addressed for the specified comparisons.** Each matched detector cell includes a pointwise component interval. Fixed and paired tables give counts, paired intervals and Holm-adjusted component sign-flip tests. Other baselines are descriptive. No inferential tests were added to timing cells or single-arm pilots. [Panels](../results/v3/tables/PANELS.md) · [Paired tests](../results/v3/tables/PAIRED.md) |
| 2.2 | Threshold rules and fair baselines | §§VII, IX, X-A, XI-A–B and XII. Tables II–IV and supplement. | **Addressed.** Frozen decisions use the registered channel tiers. Empirical caps use whole ties and integer budgets. The native PDF path already incurs 67 benign failures against a maximum budget of 59. Llama Prompt Guard 2 returned HTTP 401 and has no invented score. [Controls](../EVALUATION_REPORT.md#2-frozen-and-matched-comparisons) |
| 2.3 | Independent document test | §§VIII-B–C, XI-D, XII and XIV-A. Table II. | **Addressed within local custody.** Post-freeze Fused recall is 407/836 PDF and 448/838 HTML. Matched benign hiding twins received 17 alerts per format. Twin counts are separate from the primary benign pool. [Twin results](../EVALUATION_REPORT.md#matched-hiding-twins-and-source-localization) |
| 2.4 | End-to-end success, attempts and action effects | §§IV, V-C, XI-F–G and XIV-B–C. Tables I, V–VI. | **Partial.** Each original mode completed 12/102 benign cases. Authority-control attempts were 2/36 without middleware and 0/36 under full policy, adjusted p = 1. Full policy emitted attempts on 12/12 benign long-context cases. Separate unprotected QA and tool pilots each scored 20/20. The benign coordinate probe preserved a fact. With zero rewrites in 798 archived native decisions, recovered utility and live adversarial ASR remain unestimated. [Pilot](../PHASE45_PREFLIGHT_REPORT.md) · [Five modes](../E2E_ADAPTIVE_SYSTEMS_REPORT.md#outcomes) |
| 2.5 | Format breadth | Title, abstract, §§I, V and XIV-C. Fig. 1 and Table III. | **Addressed by narrowing scope.** Direct, intact and split retrieval, rendered PDF and static HTML are the evaluated inputs. OCR belongs to the PDF reader. Spreadsheet, standalone image and repository support appear only as future work. |
| 2.6 | Calibration overlap and choice | §§VII–VIII, X-A and XII. Supplementary budget replay. | **Addressed with assumptions.** Each group contributes 12,000 calibration roots. The study records zero prohibited intersections with the holdout under the registered checks. Development reuse and 46,074 components among 48,000 calibration roots limit population guarantees. [Architecture](../ARCHITECTURE_CHANGELOG.md#independent-score-locks-and-conditional-thresholds) · [Holdout audit](../EVALUATION_REPORT.md#1-admission-and-integrity) |
| 2.7 | Sources, preprocessing, configuration and access | §§V–VIII, XIII. Fig. 1 and supplementary identifiers and sources. | **Addressed for score replay.** Source revisions, model identifiers, window sizes, fold roles, GPU and command are supplied. The verified public repository uses the spelling [promptshiedX](https://github.com/varunagarwal13/promptshiedX). The frozen checkout supplies the study artifacts. Local raw bytes and weights are needed for deeper verification. [Development lineage](../reports/v2/LINEAGE.md) · [Replay](../results/v3/REPLAY.md) |

## Review 3

| Item | Concern | Revision and location | Evidence and disposition |
|---|---|---|---|
| 3.1 | Reconcile subset and pooled FPR | §III-A and supplementary artifact identifiers. | **Addressed.** The historical pooled loose FPR of 20.94845% was double-rounded to 21.0%. Across shared token lengths the direct rate was 61.48% versus 0.490% for standardized retrieval. The replay is a separate historical observation. The supplement binds the blueprint hash. [Approved excerpt](historical_excerpt.txt) |
| 3.2 | Compressed comparison and collisions | Tables II–IV (pp. 4–6). | **Addressed.** A full-width booktabs layout separates method names, panel counts and common-cap estimates. The paired tests occupy a separate table. Each detector name occupies one line. |
| 3.3 | Overall formatting | Main paper and supplement, all pages. | **Addressed.** The four supplied author records retain their original addresses. The action column has an explicit gutter. All figures are vector PDFs. The release checks cover every rendered page, embedded fonts, references and box overflow. |

## New diagnostics and unresolved evidence

* **1.1 and 2.6** — The order statistic follows existing Neyman–Pearson work. [Replayed cutoffs](../diagnostics/v3/budget.json) use only signed calibration. [Post-hoc impacts](../diagnostics/v3/impact.json) change no deployment decision. The smaller family exceeds the nominal split target on this holdout.
* **1.2, 1.3 and 2.3** — The [forensic audit](../HOSTILE_LOOPHOLE_AUDIT.md) separates field lexical and parser contributions. A crop recovered text for all 67 empty benign scans, with only 35 exact after whitespace normalization. Fresh academic PDFs test reader coverage only. Frozen results stand.
* **1.5 and 2.4** — The native trigger was never met. The replay tests verify the edit mechanism separately. Real intervention utility, independently adjudicated live ASR and adaptive robustness remain open.
* **3.3** — Eight IEEEtran pages meet the project brief. Venue acceptance, template and supplementary-material permissions require separate confirmation.

## Verification scope

Run `python paper/verify_paper_numbers.py` at the repository root. The script resolves the original catalogs from Git, checks the evidence file digests and reconstructs table rows in order. Prose annotations select the corresponding source lines and numeric positions. The historical extract is bound to the original blueprint when present. The native-decision total is the sum of the archived direct, retrieval, PDF and HTML counts. Author addresses, bibliographic identifiers and TeX layout tokens are checked separately from experimental measurements.

The figure sources are the first page of [the original vector collection](../results/v3/plots/figures.pdf) and the [concurrency SVG](../results/v4/plots/concurrency.svg). The print conversion retains their plotted paths. The author and project-link switch is `\blindtrue` in the TeX preamble. The release uses the named version.
