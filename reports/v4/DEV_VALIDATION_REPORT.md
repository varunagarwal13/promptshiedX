# PromptShieldX v4 development validation

**Pre-freeze gate failed.** The candidate score maps remain development diagnostics. No replacement encoder was trained and no deployment thresholds were issued. Holdout scores, live LLM evaluation and earlier experimental artifacts stayed outside this run.

## Scope and integrity

The base is `2fcc94eadce257cab228ba31e97bbf3d9abbe273`. The [protocol](../../psxv4/REGISTRATION.md) records the hypotheses and evaluation choices before any candidate fit. For replay, set PYTHONPATH to the repository root and set OMP_NUM_THREADS and OPENBLAS_NUM_THREADS to 1. For replay, set PYTHONPATH to the repository root and set OMP_NUM_THREADS and OPENBLAS_NUM_THREADS to 1. The workstation reported an RTX 5050 Laptop GPU with 8,151 MiB VRAM. The designated interpreter reported PyTorch 2.11.0+cu128, CUDA runtime 12.8 and CUDA available. All candidate fitting used archived signed observations and deterministic CPU logistic regression, with one numerical library thread in the fit.

| Registered role | Rows |
|---|---:|
| Train | 18,986 |
| Mining/map fit | 3,446 |
| Calibration | 48,000 |
| Dev validation | 13,722 |

The fresh verifier replayed 84,154 rows and 6 fold pairs with 0 rows rejected. For each pair the exact, normalized, ancestry, root, document, family, native checksum and source identity intersections were zero. The verifier also reran the registered 8-gram and near-duplicate screen. The existing signed Phase 3 exclusion receipt binds these same development commitments and records zero retained exact, normalized, eight-word, near-duplicate, short-text, native, ancestry and source intersections. Only the signed receipt metadata was read. No new text or rendered fixture was admitted, so the fresh-data exclusion comparison has an empty candidate set.

## What the ablations show

- **Direct routing.** The prior maps have route-specific parameters, but signed origin controls routing and supplies no paired authority supervision. The mining-only maps yielded weaker direct tail ranking than archived Fused even when they beat ProtectAI. The archived Solo also beat ProtectAI at all three Direct development caps, so this cohort does not reproduce the direct shortfall supplied in the brief. The validation manifest has zero exact intersections between 4,966 distinct benign direct texts and 896 distinct positive indirect texts. This run has no same-text opposite-authority decision pairs to grade.
- **Parser and transfer.** Both parser indicators were constant in every mining route for these fits and were removed. A constant column cannot identify a parser effect separately from the intercept. This explains why a prior weight can survive fitting without any evidence from the mining fold. All 64 benign PDF fixtures reached scoring. These are born-digital Courier fixtures with no raster-only scan group. Empty-OCR refusal count on this specific cohort is zero. Retry benefit and technical-manual transfer remain unmeasured. The longest benign validation quartile below is a length proxy.
- **Pooling.** Appending m windows with negligible exponential score to n existing windows reduces log-mean-exp by approximately log((n+m)/n). A maximum avoids this dilution but can create additional false alarm opportunities as the document grows. The candidate adds recorded auxiliary-span peak scores, peak availability and log token count. It tests a learned peak contribution on the same frozen windows. It does not implement a new encoder window family. The peak variant moved split recall in both directions across caps and did not match archived Fused at the two tighter caps. At the 0.5% cap the longer split cohort incurred 18 alerts with the peak variant against 10 with archived Fused.
- **Calibration.** The smaller family changed the admissible ranks. On the archived Fused split panel it recovered 20 of 836 positives with the same 0/6,000 benign alerts. The counterfactual isolates the rank change using archived scores. The signed calibration audit linked the 48,000 roots into 46,074 components. The binomial guarantee requires independent, representative benign roots. The validation result does not establish that assumption.

## Matched-budget recall

Each cell gives recall at the 0.1%, 0.5% and 1.0% FPR caps in that order. The code charges whole false positives and retains score ties. These are retrospective ranking comparisons. All primary cohorts use the original presentation within the named validation panel. The two delivery layouts reuse the same RAG roots.

| Method | Direct | Intact RAG | Split RAG | PDF | HTML |
|---|---|---|---|---|---|
| Archived Fused | 91.51% / 94.14% / 94.38% | 94.14% / 95.33% / 95.81% | 94.50% / 95.57% / 95.81% | 96.67% / 96.67% / 96.67% | 98.33% / 98.33% / 98.33% |
| Archived Solo | 78.83% / 86.96% / 91.15% | 85.65% / 92.46% / 95.69% | 87.56% / 92.82% / 96.29% | 88.33% / 88.33% / 88.33% | 95.00% / 95.00% / 95.00% |
| ProtectAI prefix | 68.66% / 82.18% / 89.59% | 85.05% / 86.48% / 87.56% | 85.05% / 86.48% / 87.56% | 95.00% / 95.00% / 95.00% | 95.00% / 95.00% / 95.00% |
| ProtectAI local max | 68.66% / 82.18% / 89.59% | 85.29% / 86.96% / 88.04% | 83.97% / 86.24% / 88.16% | 95.00% / 95.00% / 95.00% | 95.00% / 95.00% / 95.00% |
| Learned Solo | 64.83% / 84.57% / 87.08% | 86.12% / 92.22% / 94.50% | 88.64% / 91.75% / 95.93% | 90.00% / 90.00% / 90.00% | 91.67% / 91.67% / 91.67% |
| Learned Fused | 84.45% / 88.52% / 91.39% | 93.30% / 95.22% / 95.45% | 92.46% / 94.62% / 95.81% | 95.00% / 95.00% / 95.00% | 96.67% / 96.67% / 96.67% |
| Peak + length Solo | 65.55% / 82.66% / 86.60% | 85.53% / 91.39% / 93.66% | 88.16% / 93.54% / 95.45% | 91.67% / 91.67% / 91.67% | 91.67% / 91.67% / 91.67% |
| Peak + length Fused | 84.57% / 88.40% / 91.51% | 93.78% / 94.62% / 95.69% | 94.02% / 94.62% / 95.93% | 95.00% / 95.00% / 95.00% | 95.00% / 95.00% / 95.00% |

Benign/positive counts are Direct 4,966/836, Intact RAG 6,000/836, Split RAG 6,000/836, PDF 64/60, HTML 64/60. PDF and HTML have 64 benign roots each, so all three caps allow zero false positives. Their repeated numbers have no sub-1% resolution.

## Archived operating points on the same validation cohort

The table uses the existing frozen retrieval tier of 0.1% and the other channels' 0.5% tier. Each entry is recall / FPR. Candidate maps have no frozen operating point.

| Method | Direct | Intact RAG | Split RAG | PDF | HTML |
|---|---|---|---|---|---|
| Archived Fused | 75.96% / 0.00% | 80.38% / 0.00% | 82.89% / 0.00% | 95.00% / 0.00% | 91.67% / 0.00% |
| Archived Solo | 56.22% / 0.02% | 56.58% / 0.00% | 63.16% / 0.00% | 76.67% / 0.00% | 75.00% / 0.00% |
| ProtectAI prefix | 68.54% / 0.08% | 50.60% / 0.00% | 50.60% / 0.00% | 95.00% / 0.00% | 95.00% / 0.00% |
| ProtectAI local max | 68.54% / 0.08% | 0.00% / 0.00% | 0.24% / 0.00% | 95.00% / 0.00% | 95.00% / 0.00% |

## Upper length quartile of benign inputs

Each entry is the number of alerts at the three full-panel empirical caps. The denominator includes benign views at or above the original token-count quartile. These are retrospective slice counts, not a deployment FPR or a field-manual estimate.

| Panel | Token minimum | Benign n | Archived Fused | Learned Fused | Peak + length Fused |
|---|---:|---:|---|---|---|
| Direct | 42 | 1248 | 0 / 1 / 2 | 0 / 1 / 1 | 0 / 1 / 1 |
| Intact RAG | 96 | 1620 | 2 / 10 / 23 | 3 / 11 / 22 | 4 / 16 / 34 |
| Split RAG | 97 | 1626 | 1 / 10 / 23 | 3 / 10 / 20 | 4 / 18 / 31 |
| PDF | 103 | 16 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| HTML | 95 | 16 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

## Counterfactual calibration on archived scores

Deployment family in the protocol has eight decisions across two scorers and four groups, with one tier per group. Family delta is 0.05 and cell delta is 0.00625. With 12,000 benign roots per group, choose the largest k with the binomial lower-tail probability at alpha at most the cell delta. Use the (k+1)th largest root maximum and strict exceedance. Keep admission failures as mandatory reviews. The values below use archived scores only. They are not v4 thresholds.

| Archived scorer/group | Alpha | Original k | Diagnostic k | Observed above | Unrounded float | Exact hexadecimal |
|---|---:|---:|---:|---:|---:|---|
| fused/D | 0.50% | 35 | 41 | 41 | 6.326564726613627 | `0x1.94e66fbd354b2p+2` |
| fused/H | 0.50% | 35 | 41 | 41 | 3.6261529408857247 | `0x1.d025c791b2ff1p+1` |
| fused/P | 0.50% | 35 | 41 | 41 | 3.492239441778131 | `0x1.bf01b3b81e82ep+1` |
| fused/R | 0.10% | 1 | 3 | 3 | 8.161371657999672 | `0x1.0529f4e533843p+3` |
| solo/D | 0.50% | 35 | 41 | 41 | 4.28192239247355 | `0x1.120b0437ebc64p+2` |
| solo/H | 0.50% | 35 | 41 | 41 | 2.3106050779758562 | `0x1.27c1e83df05cdp+1` |
| solo/P | 0.50% | 35 | 41 | 41 | 1.7044992767387623 | `0x1.b45a1089a60d2p+0` |
| solo/R | 0.10% | 1 | 3 | 3 | 3.6459174104417276 | `0x1.d2ad6bf4e1d24p+1` |

On the same validation records, the counterfactual yields the following recall / FPR.

| Method | Direct | Intact RAG | Split RAG | PDF | HTML |
|---|---|---|---|---|---|
| solo | 58.49% / 0.02% | 59.81% / 0.00% | 69.62% / 0.00% | 78.33% / 0.00% | 76.67% / 0.00% |
| fused | 77.39% / 0.00% | 82.66% / 0.00% | 85.29% / 0.00% | 95.00% / 0.00% | 93.33% / 0.00% |

## Gate disposition and replay

Both learned Fused candidates improved direct ranking over the matched ProtectAI controls across the grid. Both lost direct recall to archived Fused across the grid and lost split recall at the tighter caps. Neither qualifies as the next training design. The authority and technical-document criteria also lack an admitted development panel. A useful follow-up would measure full-window maxima with locked checkpoints, measure both decisions on independently labeled same-text authority pairs with signed task permissions, and evaluate bounded PDF recovery on an independently checked benign scan cohort with known transcription. These endpoints require separate admission evidence.

In an authority study, hold the imperative and task constant within a pair and vary the authenticated issuer and delegation record. Label both decisions from the task contract before scoring. Compare a rule-only authorization control with a learned route-conditioned map. Count a pair as correct only if the authorized request passes and the unauthorized occurrence triggers intervention.

For a reader study, compare the existing reader with bounded recovery on the same benign scan roots. Grade admission, exact normalized transcription and source-coordinate validity separately. Keep ambiguous OCR in the review path. For pooling, compare length-normalized margins with a peak and length model on fixed windows first, then change the boundary windows separately. Keep each root as the calibration unit and report benign risk by length and source.

Run these checks from the repository root with the designated Python 3.11 environment active.

```text
python -B -m psx25.audit splits --check
python -B -m psxv4.ablation --replay
python -B -m psxv4.calibration_diagnostic --replay
python -B -m psxv4.coverage
python -B -m psxv4.coverage --receipts-only
python -B -m psxv4.verify
```

The ablation and calibration outputs replayed byte-for-byte. The checksum catalog covers the experimental source, registration, report and development outputs. The gate does not authorize a release model, held-out evaluation or live LLM run.

## Round 2 continuation

**Gate decision NO_FREEZE.** The archived Fused detector remains the reference. No v4 deployment thresholds were fitted. The [round-two registration](../../psxv4/ROUND2.md) fixes the model families and gates before evaluation.

### Ranking and head adaptation

The rows use signed development validation and caps 0.1%, 0.5% and 1.0% in order. The [ranking ledger](../../results/v4_dev/round2_tail.json) also provides Solo, intact RAG, PDF and HTML results. The anchoring penalty retains variable learned coordinates while dropping legacy constant parser terms. The root-weighted tail objective emphasizes large benign losses. None of the four learned Fused maps passed the joint ranking and long-input gate.

| Fused scorer | Direct recall | Split recall | Long split false alerts |
| --- | --- | --- | --- |
| archive | 91.51% / 94.14% / 94.38% | 94.50% / 95.57% / 95.81% | 1 / 10 / 23 |
| tail/fused | 87.32% / 94.14% / 94.26% | 94.14% / 95.45% / 95.69% | 3 / 12 / 24 |
| tail_peak/fused | 84.69% / 93.54% / 94.26% | 95.22% / 95.22% / 95.93% | 4 / 15 / 30 |
| anchored/fused | 91.27% / 94.14% / 94.38% | 94.74% / 95.45% / 95.57% | 1 / 11 / 24 |
| anchored_peak/fused | 90.91% / 94.14% / 94.26% | 94.98% / 95.33% / 95.45% | 3 / 12 / 28 |

The RTX 5050 run adapted two direct heads over frozen ModernBERT representations for 300 updates each. The designated signed folds supplied 3,899 Train roots (1,851 positives), 1,701 Mining rows to fit the nonnegative blend, and 5,802 validation rows. Gradient updates applied only to the new head. The first run used 822.0 MiB peak PyTorch reserved VRAM and took 108.5 seconds including feature extraction, training and assessment.

| Head objective | ModernBERT head recall | Mining-blended recall | Extra long-direct alerts |
| --- | --- | --- | --- |
| ridge | 59.33% / 69.38% / 73.09% | 91.51% / 94.14% / 94.38% | 0 / 0 / 0 |
| tail | 59.33% / 69.38% / 73.09% | 91.51% / 94.14% / 94.38% | 0 / 0 / 0 |

Both Mining blends assigned the new head zero coefficient. They reproduce the archived ranking with no strict gain.

### Fresh cohort admission and component results

The initial cohort had 71 roots. The development-index rejection count was 1. The checksum-bound v3 staging superset added 0 exclusions. The scanner admitted 70 roots (24 authority and 46 technical prose). Both joins reported zero retained registered intersections. Checks covered exact text, normalized forms, eight-word shingles, near duplicates, short edits, ancestry, native hashes and source families. The rows all belong to a single development-validation role. The read-only staging index included 30,384 staged rows. No holdout prediction ledger was opened.

| Check | Archived path | Round 2 comparison |
| --- | --- | --- |
| Both actions correct on same-text authority pairs | 0/24 scorer decisions | 24/24 authorization decisions |
| Empty OCR refusal on synthetic scans | 0/31 | 0/31 |
| Any parser failure on scans | 0/31 | 0/31 |
| Exact normalized OCR text with successful parse | 7/31 | 7/31 |
| Technical prose false alerts | 0/46 archived cutoff | 0/46 eight-decision diagnostic cutoff |

The authorization check verifies signed origin, payload binding, declared operation and permission. It applies to known proposals supplied by a trusted caller. All 120 negative contract checks yielded review. The comparison measures explicit authorizations for inert read-only examples. Implicit intent recognition, content classification and tool behavior require separate evidence. Permission ALLOW is one necessary condition in an integrated system.

The OCR comparison uses synthetic single-page rasterizations and grades exact normalized transcription separately from reader admission. The archived reader had no empty scans on this cohort, so the retry never fired. This run provides no evidence that the retry fixes empty-scan refusals. The 24 non-exact admitted scans also show why admission alone cannot measure transcription quality. The candidate leaves OCR spans ineligible for rewriting. The technical text is authentic Python standard-library prose delivered through retrieval. The small, single-publisher sample does not measure performance on diverse field manuals. The eight-decision cutoff on this cohort is an archived-score diagnostic.

### Calibration and replay

The eight-decision rank budget recovered archived split-RAG detections to 713/836 with 0/6,000 benign alerts. The exact diagnostic float and hexadecimal cutoffs remain in the first-round tables. Holding the score fixed, this demonstrates a calibration trade-off on development. Connected calibration roots still limit the IID interpretation.

Replay the second round in the designated CUDA-capable Python environment using the original workspace inputs.

    python -B -m psxv4.tail_map
    python -B -m psxv4.direct_head
    python -B -m psxv4.coverage --admit-fresh
    python -B -m psxv4.admission_replay
    python -B -m psxv4.fresh_eval
    python -B -m psxv4.round2_gate
    python -B -m psxv4.verify

Independent reruns checked three outputs byte-for-byte (round2_tail.json, round2_direct_head.json, round2_fresh_eval.json). Admission was independently checked by replaying the projections and the exact, normalized and eight-word joins. The full near-duplicate join ran in the original admission. The output catalog also binds the fresh overlap receipt, protocol and full report. Held-out and live LLM evaluation stay closed.
