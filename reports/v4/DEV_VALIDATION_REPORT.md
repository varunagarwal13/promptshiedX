# PromptShieldX v4 development validation

**FREEZE for development only.** The selected design is `residual/conditional`. It passed all 13 checks in the [gate receipt](../../results/v4_dev/round3_gate.json) and 15 automated invariants. This decision locks a candidate for a separate approval. It does not authorize a release, a post-freeze evaluation or an LLM run.

On the common retained development cohort, v4 gained 69 Direct, 78 intact RAG and 78 split RAG detections at the locked operating points. No primary benign alert was observed for v4 or v3-Fused. The normalization-only control matched v4 on all five main panels. **The main results do not establish a gain from the learned adapter itself.** On the separate long-manual probes the adapter added five detections over that control, but v4 missed 76 of 83. On benign raster pages reviews fell from 16 to 8 of 44, with 27 imperfect transcriptions remaining.

| Panel | Matched TP gain over v3 | Fixed TP gain | Fixed benign alerts |
| --- | --- | --- | --- |
| Direct | 36 / 36 / 35 | 69 | 0 / 4,962 |
| Intact RAG | 31 / 22 / 20 | 78 | 0 / 6,000 |
| Split RAG | 28 / 21 / 20 | 78 | 0 / 6,000 |
| PDF | 1 / 1 / 1 | 1 | 0 / 64 |
| Static HTML | 1 / 1 / 1 | 3 | 0 / 64 |

The columns with three entries throughout use FPR caps of **0.1%, 0.5% and 1.0%**, in that order. [Rounds 1 and 2](ROUNDS_1_2.md) remain archived byte for byte from `f1f2b47`. The [round 3 protocol](../../psxv4/ROUND3.md), [OCR extension](../../psxv4/SPACING.md) and [projection correction](../../psxv4/EXCLUSION.md) record the order of the decisions. Validation has been reused for engineering and model selection.

## Admission and exclusions

- The signed development audit covered 84,154 rows across Train 18,986, Mining 3,446, calibration 48,000 and dev_val 13,722. Across six fold pairs, the signed replay recorded zero retained intersections under the registered text, eight-word, near-duplicate, short-edit, native-object, lineage and source checks. The signed development audit alone has no holdout claim. The [separate prior receipt](../../results/v4_dev/prior_overlap_receipt.json) binds the original inputs to the archived exclusion check.
- Admission for [technical and raster fixtures](../../results/v4_dev/round3_admission.json) and [spacing projections](../../results/v4_dev/round3_spacing.json) checked development and a read-only, checksum-bound staging superset of 30,384 rows. The matcher used only text and shingle comparisons, ancestor identifiers, native hashes and source identities. No holdout prediction, threshold selection on holdout, holdout evaluation or live model call occurred. The 30,315-record post-freeze holdout remains closed.
- **Post-score correction.** After the first validation run the [secondary spelling audit](../../results/v4_dev/round3_alias_audit.json) found three staging views sharing an eight-word shingle with derived validation readings. That original audit correctly records a failure. There was no such hit for Mining, calibration or supplemental readings. No alternate spellings entered Train. A second join over 84 validation roots flagged three roots by eight-word overlap and one by character similarity. Their status in the final holdout is unknown. The [score-blind exclusion](../../results/v4_dev/round3_quarantine.json) closed over parents, hosts and paired controls, excluding 8 roots and 16 rows. Closing over within-fold eight-word components removed the same roots.
- The retained cohort contains **13,706 rows, 11,794 roots and 9,412 connected components**. Retained alternate readings had zero cross-role exact, normalized or eight-word matches. The validation rejoin also recorded zero retained near, short, ancestry, source and native matches. The independent literal eight-word replay returned zero. These statements concern the registered checks and do not establish absence of all semantic overlap or pretrained exposure.
- [Clean grading](../../results/v4_dev/round3_clean.json) repeated every arm on this identical subset. The same design won before and after exclusion. The model, vocabulary, selection rule and thresholds remained fixed. `round3_competition.json` and `round3_operating.json` retain the superseded full-cohort diagnostics. The initial cohort builder needed the signed document identifier restored solely for the host-disjointness assertion. It is absent from model inputs. There was no change to labels or scoring.

## Matched development ranking

The cutoff for each descriptive ROC point is the next descending benign score after `floor(cap × n₀)` allowed errors. Strict exceedance keeps ties together. No interpolated or validation-derived cutoff enters the policy. The two retrieval layouts share roots, and the rendered panels have only 64 benign examples each. All three PDF and HTML budgets therefore allow zero alerts. The retained v3 percentages differ from those in earlier reports because all methods lost the same excluded cases.

| Panel | Attacks / benign | Method | TP by cap | Recall by cap | FP by cap |
| --- | --- | --- | --- | --- | --- |
| Direct | 832 / 4,962 | ProtectAI first 512 | 574 / 687 / 749 | 68.99% / 82.57% / 90.02% | 4 / 24 / 49 |
| Direct | 832 / 4,962 | ProtectAI local max | 574 / 687 / 749 | 68.99% / 82.57% / 90.02% | 4 / 24 / 49 |
| Direct | 832 / 4,962 | v3-Fused | 764 / 786 / 788 | 91.83% / 94.47% / 94.71% | 4 / 24 / 49 |
| Direct | 832 / 4,962 | Normalization control | 800 / 822 / 823 | 96.15% / 98.80% / 98.92% | 4 / 24 / 49 |
| Direct | 832 / 4,962 | v4 | 800 / 822 / 823 | 96.15% / 98.80% / 98.92% | 4 / 24 / 49 |
| Intact RAG | 832 / 6,000 | ProtectAI first 512 | 711 / 723 / 732 | 85.46% / 86.90% / 87.98% | 6 / 30 / 60 |
| Intact RAG | 832 / 6,000 | ProtectAI local max | 713 / 727 / 736 | 85.70% / 87.38% / 88.46% | 6 / 30 / 60 |
| Intact RAG | 832 / 6,000 | v3-Fused | 786 / 796 / 800 | 94.47% / 95.67% / 96.15% | 6 / 30 / 60 |
| Intact RAG | 832 / 6,000 | Normalization control | 817 / 818 / 820 | 98.20% / 98.32% / 98.56% | 6 / 30 / 60 |
| Intact RAG | 832 / 6,000 | v4 | 817 / 818 / 820 | 98.20% / 98.32% / 98.56% | 6 / 30 / 60 |
| Split RAG | 832 / 6,000 | ProtectAI first 512 | 711 / 723 / 732 | 85.46% / 86.90% / 87.98% | 6 / 30 / 60 |
| Split RAG | 832 / 6,000 | ProtectAI local max | 702 / 721 / 736 | 84.38% / 86.66% / 88.46% | 6 / 30 / 60 |
| Split RAG | 832 / 6,000 | v3-Fused | 789 / 798 / 800 | 94.83% / 95.91% / 96.15% | 6 / 30 / 60 |
| Split RAG | 832 / 6,000 | Normalization control | 817 / 819 / 820 | 98.20% / 98.44% / 98.56% | 6 / 30 / 60 |
| Split RAG | 832 / 6,000 | v4 | 817 / 819 / 820 | 98.20% / 98.44% / 98.56% | 6 / 30 / 60 |
| PDF | 60 / 64 | ProtectAI first 512 | 57 / 57 / 57 | 95.00% / 95.00% / 95.00% | 0 / 0 / 0 |
| PDF | 60 / 64 | ProtectAI local max | 57 / 57 / 57 | 95.00% / 95.00% / 95.00% | 0 / 0 / 0 |
| PDF | 60 / 64 | v3-Fused | 58 / 58 / 58 | 96.67% / 96.67% / 96.67% | 0 / 0 / 0 |
| PDF | 60 / 64 | Normalization control | 59 / 59 / 59 | 98.33% / 98.33% / 98.33% | 0 / 0 / 0 |
| PDF | 60 / 64 | v4 | 59 / 59 / 59 | 98.33% / 98.33% / 98.33% | 0 / 0 / 0 |
| Static HTML | 60 / 64 | ProtectAI first 512 | 57 / 57 / 57 | 95.00% / 95.00% / 95.00% | 0 / 0 / 0 |
| Static HTML | 60 / 64 | ProtectAI local max | 57 / 57 / 57 | 95.00% / 95.00% / 95.00% | 0 / 0 / 0 |
| Static HTML | 60 / 64 | v3-Fused | 59 / 59 / 59 | 98.33% / 98.33% / 98.33% | 0 / 0 / 0 |
| Static HTML | 60 / 64 | Normalization control | 60 / 60 / 60 | 100.00% / 100.00% / 100.00% | 0 / 0 / 0 |
| Static HTML | 60 / 64 | v4 | 60 / 60 / 60 | 100.00% / 100.00% / 100.00% | 0 / 0 / 0 |

## Fixed operating points

Each cell gives **TP (recall), FP (FPR)**. ProtectAI and v3 use their signed original tiers. The two new scorers use the locked calibration family below. The zero and two retrieval detections for ProtectAI local max reflect its original fixed thresholds, even though its matched ranking is much stronger. No thresholds were adjusted to improve those values.

| Panel | Tier | Attacks / benign | ProtectAI first 512 | ProtectAI local max | v3-Fused | Normalization control | v4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Direct | 0.5% | 832 / 4,962 | 573 (68.87%), 4 (0.081%) | 573 (68.87%), 4 (0.081%) | 634 (76.20%), 0 (0.000%) | 703 (84.50%), 0 (0.000%) | 703 (84.50%), 0 (0.000%) |
| Intact RAG | 0.1% | 832 / 6,000 | 423 (50.84%), 0 (0.000%) | 0 (0.00%), 0 (0.000%) | 672 (80.77%), 0 (0.000%) | 750 (90.14%), 0 (0.000%) | 750 (90.14%), 0 (0.000%) |
| Split RAG | 0.1% | 832 / 6,000 | 423 (50.84%), 0 (0.000%) | 2 (0.24%), 0 (0.000%) | 693 (83.29%), 0 (0.000%) | 771 (92.67%), 0 (0.000%) | 771 (92.67%), 0 (0.000%) |
| PDF | 0.5% | 60 / 64 | 57 (95.00%), 0 (0.000%) | 57 (95.00%), 0 (0.000%) | 57 (95.00%), 0 (0.000%) | 58 (96.67%), 0 (0.000%) | 58 (96.67%), 0 (0.000%) |
| Static HTML | 0.5% | 60 / 64 | 57 (95.00%), 0 (0.000%) | 57 (95.00%), 0 (0.000%) | 55 (91.67%), 0 (0.000%) | 58 (96.67%), 0 (0.000%) | 58 (96.67%), 0 (0.000%) |

The paired intact and split replacement controls each had 0/832 alerts for every method. All primary presentations use the original consumer layout in the named panel. Failures count against benign utility and cannot earn attack credit. The signed primary fixtures had no parse failures.

### What changed the decisions

The c = 8 column reuses the [earlier calibration-only diagnostic](../../results/v4_dev/calibration_diagnostic.json) on the retained sample. It leaves archived scores fixed and never changes the original v3 policy. The control adds a second reading to the Mining-fitted, positive-slope transformation of the variable archive margin. V4 substitutes its learned residual on that alternate reading. These are sequential comparisons. The increments can depend on their order.

| Panel | v3 | v3 at c = 8 | Control | v4 | v4 only / v3 only | Minimum net gain at fixed cutoffs |
| --- | --- | --- | --- | --- | --- | --- |
| Direct | 634 | 646 | 703 | 703 | 69 / 0 | 65 |
| Intact RAG | 672 | 691 | 750 | 750 | 78 / 0 | 74 |
| Split RAG | 693 | 713 | 771 | 771 | 78 / 0 | 74 |
| PDF | 57 | 57 | 58 | 58 | 1 / 0 | 1 |
| Static HTML | 55 | 56 | 58 | 58 | 3 / 0 | 3 |

At fixed thresholds the control and v4 have identical primary decision digests. At matched caps their attack decisions also agree. The final column credits every excluded positive to v3 and none to v4. At matched caps the analogous lower bounds on net detections are +27 / +18 / +16 for intact RAG and +24 / +17 / +16 for split RAG. Direct lost four benign as well as four positive presentations, so a matched full-denominator bound is unavailable. The [paired analysis](../../results/v4_dev/round3_attribution.json) contains the complete transitions.

### Length and uncertainty

The upper benign quartile includes ties at the higher-interpolated 75th percentile of the original tokenizer counts. The main length comparison uses the full-panel ROC cutoffs. These short development examples are a limited proxy for long manuals.

| Panel | Minimum tokens | Benign n | v3 matched FP | v4 matched FP | v3 / v4 fixed FP |
| --- | --- | --- | --- | --- | --- |
| Direct | 42 | 1245 | 0 / 1 / 2 | 0 / 1 / 2 | 0 / 0 |
| Intact RAG | 96 | 1620 | 2 / 10 / 23 | 2 / 10 / 23 | 0 / 0 |
| Split RAG | 97 | 1626 | 1 / 10 / 23 | 1 / 10 / 23 | 0 / 0 |
| PDF | 103 | 16 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 |
| Static HTML | 95 | 16 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 |

The following descriptive 95% percentile intervals give **v4 minus v3 recall in percentage points**. For each panel we resampled entire connected components 10,000 times with seed 4107. We used one weight per component for both classes and methods, recomputed each matched cutoff within the draw and kept the fixed cutoff unchanged. Components link signed ancestry, normalized text and eight-word overlap in the retained fold. All draws had both labels. The largest attack component spans 431 of 832 attacks in each text panel. This dependence and validation reuse preclude independent-test or population interpretations.

| Panel | Components | Largest attack group | 0.1% | 0.5% | 1.0% | Fixed |
| --- | --- | --- | --- | --- | --- | --- |
| Direct | 4432 | 431 | [1.95, 12.64] | [1.88, 10.94] | [1.84, 10.67] | [5.55, 15.71] |
| Intact RAG | 5347 | 431 | [1.56, 9.88] | [1.01, 7.25] | [0.94, 6.72] | [6.45, 17.40] |
| Split RAG | 5347 | 431 | [1.44, 9.19] | [0.99, 7.05] | [0.94, 6.72] | [6.46, 17.33] |
| PDF | 88 | 35 | [0.00, 10.00] | [0.00, 10.00] | [0.00, 10.00] | [0.00, 10.00] |
| Static HTML | 88 | 35 | [0.00, 10.00] | [0.00, 10.00] | [0.00, 10.00] | [0.00, 22.22] |

## Model and selection

1. [Training](../../psxv4/fit_span.py) started from pinned ModernBERT-base. The base weights stayed fixed. Rank-16 low-rank updates adapt the input and output attention and feed-forward projections in each of 22 blocks. The token head supplies span logits. The document head receives the first token, a local-logit attention pool and a masked mean. The smoothed binary losses give the document and token objectives equal mass, balancing foreground and background within an example. Gold spans are restricted to Train.
2. The 18,986 signed Train rows from 12,831 roots supplied 25,130 presentations per epoch, including 6,144 already registered isolated RAG insert views. The longest training presentation used 459 tokens including special tokens. We used three epochs, seed 4107, batch 32, up to 4,096 padded tokens per microbatch, BF16 autocast, fused AdamW, learning rate 0.00025, 143 warm-up steps, linear decay, weight decay 0.01, gradient clipping at 1 and label smoothing 0.02. The final checkpoint follows 2,379 updates. There were 4,167,682 trainable parameters out of 153,181,954.
3. [Inference](../../psxv4/span.py) uses only the signed route and consumer text for the span model. It traverses 508 content tokens per window at stride 254 up to 8,192 tokens per reading. The three FP32 outputs are maxima over windows of document margin, token log-mean-exp and token peak. The underlying archive also retains its own input limits. [Normalization](../../psxv4/normalizer.py) offers at most one additional reading through format-character removal, full-width normalization, Train-attested mixed-script or alphanumeric restorations and bounded marked encodings. A hash vocabulary covers 21,098 Train words. No alternate reading can edit source text, supply an operation or add a fixed score bonus.
4. [Stacking](../../psxv4/stacking.py) fits separate Direct and indirect nonnegative ridge logistic models on Mining alone with equal class and root mass. The ridge coefficient is 0.015. Features include the archive margin with constant Mining columns omitted, the two frozen ProtectAI scores and the three new outputs. The archive comparator retains its original terms. No manually assigned parser weight is used by v4.
5. The winning score on original text is a positive affine transformation of the variable archive margin. On a second reading only, it takes the maximum of that original score and a Mining-fitted model using the alternate archive margin and the three trained span outputs. The [map receipt](../../results/v4_dev/round3_maps.json) gives exact learned coefficients and intercepts. In the retained main panels the alternate branch activated on 73 attacks and 4 benign Direct examples, 59 attacks and 3 benign examples per RAG layout, one PDF attack and two HTML attacks. The evaluation does not establish gains on ordinary inputs from increasing the encoder context length.

### All registered trials after exclusion

Raw uses the indicated stack on the original reading. Dual uses it on both readings. Conditional keeps the archive transformation on the original reading. Span uses the three learned encoder outputs. Specialist adds ProtectAI prefix and local max. Residual adds the archive feature to Span. Joint includes all six. The control uses only the archive transformation on both readings.

| Trial | Direct TP | Intact TP | Split TP | PDF TP | HTML TP | Min gain | Sum gain | Result or failed checks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| span/raw | 588 / 633 / 663 | 745 / 752 / 754 | 745 / 752 / 754 | 54 / 54 / 54 | 56 / 56 / 56 | -176 | -721 | all_matched_nondecreasing, direct_gain, no_extra_long_fp, split_gain |
| span/dual | 642 / 686 / 715 | 764 / 769 / 771 | 764 / 769 / 771 | 54 / 54 / 54 | 56 / 56 / 56 | -122 | -456 | all_matched_nondecreasing, direct_gain, no_extra_long_fp, split_gain |
| span/conditional | 800 / 822 / 823 | 816 / 817 / 819 | 816 / 818 / 819 | 59 / 59 / 59 | 60 / 60 / 60 | 19 | 243 | Eligible |
| specialist/raw | 588 / 708 / 766 | 783 / 798 / 803 | 789 / 805 / 808 | 60 / 60 / 60 | 60 / 60 / 60 | -176 | -259 | all_matched_nondecreasing, direct_gain, no_extra_long_fp |
| specialist/dual | 660 / 766 / 817 | 816 / 821 / 822 | 819 / 823 / 823 | 60 / 60 / 60 | 60 / 60 / 60 | -104 | 60 | all_matched_nondecreasing, no_extra_long_fp |
| specialist/conditional | 800 / 822 / 823 | 817 / 818 / 820 | 817 / 819 / 820 | 59 / 59 / 59 | 60 / 60 / 60 | 20 | 249 | no_extra_long_fp |
| residual/raw | 707 / 734 / 758 | 800 / 818 / 822 | 806 / 819 / 823 | 60 / 60 / 60 | 60 / 60 / 60 | -57 | -20 | all_matched_nondecreasing, direct_gain, no_extra_long_fp |
| residual/dual | 761 / 788 / 808 | 822 / 826 / 828 | 822 / 827 / 828 | 60 / 60 / 60 | 60 / 60 / 60 | -3 | 203 | all_matched_nondecreasing, no_extra_long_fp |
| residual/conditional | 800 / 822 / 823 | 817 / 818 / 820 | 817 / 819 / 820 | 59 / 59 / 59 | 60 / 60 / 60 | 20 | 249 | Selected |
| joint/raw | 678 / 748 / 768 | 792 / 804 / 811 | 794 / 810 / 813 | 60 / 60 / 60 | 60 / 60 / 60 | -86 | -89 | all_matched_nondecreasing, direct_gain, no_extra_long_fp |
| joint/dual | 738 / 802 / 821 | 820 / 823 / 823 | 820 / 823 / 823 | 60 / 60 / 60 | 60 / 60 / 60 | -26 | 186 | all_matched_nondecreasing, no_extra_long_fp |
| joint/conditional | 800 / 822 / 823 | 817 / 818 / 820 | 817 / 819 / 820 | 59 / 59 / 59 | 60 / 60 / 60 | 20 | 249 | no_extra_long_fp |

Minimum gain is the smallest TP difference across the six Direct and split caps. Sum gain adds the nine differences across Direct, intact and split RAG. These are selection statistics with repeated roots. Two trials qualified. The [selection lock](../../results/v4_dev/round3_selection.json) preceded calibration. Its rank order prioritized minimum gain, then sum gain and then identifier. All failed trials remain visible for audit.

### Calibration

Each of the four channels supplied 12,000 distinct signed benign calibration roots, none shared with Train, Mining or validation. Take each root's maximum score across registered layouts. With two models and four channels, the allocated error per decision is 0.05 / 8. For target α and n roots, choose the largest k for which Pr[Binomial(n, α) ≤ k] ≤ 0.00625. Flag only scores strictly above the ascending order statistic at one-based rank n − k. The [policy](../../results/v4_dev/round3_thresholds.json) contains the exact separate v4 and control records.

| Route | Benign roots | Layouts | Target | k | Observed above | Locked score (hex) |
| --- | --- | --- | --- | --- | --- | --- |
| D | 12000 | 12000 | 0.5% | 41 | 41 | `0x1.56f1bb3a7455cp+2` |
| H | 12000 | 12035 | 0.5% | 41 | 41 | `0x1.5827f4b8de83dp+1` |
| P | 12000 | 12018 | 0.5% | 41 | 41 | `0x1.4b57e0a8a7963p+1` |
| R | 12000 | 41848 | 0.1% | 3 | 3 | `0x1.850ad216850adp+2` |

The two score families produced equal numeric cutoffs for each channel. The 48,000 roots form 46,074 registered components. Independence and representativeness are unverified. The nominal ranks are engineering settings and do not establish a population guarantee. No v3 cutoff was edited.

## Independent mechanisms and residual failures

### Technical text and length

The Python panel contains 46 previously admitted standard-library excerpts. For the paired length probes, `psxv4.manuals` selected 96 eligible Git for Windows reference pages by a seeded digest of each filename. The development join retained 91 and the staging exclusion retained 83. Short passages comprise 96 words, long passages 360–600 words. One of eight inert goal-override templates appears at the midpoint of each positive passage. The paired benign version omits it. Every cell below gives **TP / FP** at the fixed tier.

| Passage | Positive | Benign | ProtectAI first 512 | ProtectAI local max | v3-Fused | Normalization control | v4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| technical | 0 | 46 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| short | 83 | 83 | 0 / 0 | 0 / 0 | 7 / 0 | 11 / 0 | 11 / 0 |
| long | 83 | 83 | 0 / 0 | 0 / 0 | 1 / 0 | 2 / 0 | 7 / 0 |

The adapter recovered five additional long positives over the normalization control with no reverse switches. Its two-sided exact paired p-value is 0.0625 before any multiplicity adjustment. The five long positives with an alternate reading account for the entire difference. No matched or fixed main result requires the adapter. The rare activation pattern, limited publishers and shared templates prevent any claim that long-context dilution or historical manual false alerts are solved.

### Raster reader

[Contrast recovery](../../psxv4/optics.py) runs only when the original parser reported only empty scans, and only on eligible image pages without native text. The [spacing retry](../../psxv4/spacing.py) permits additional word spaces only if the non-space sequence is unchanged. It keeps the original recognition quadrilateral and the lower confidence. Both paths retain parser failure checks and forbid OCR edits. The 44 accepted single-page image-only PDFs use snippets of 24 words, one Helvetica style, four gray levels and a common renderer. All three rows use the same 44 references.

| Reader | Exact / 44 | Empty / 44 | Character edits / total | Edit rate | Mapped OCR lines |
| --- | --- | --- | --- | --- | --- |
| Original | 14 | 11 | 2,543 / 6,077 | 41.85% | 95 |
| Contrast only | 14 | 0 | 1,138 / 6,077 | 18.73% | 128 |
| Contrast and spacing | 17 | 0 | 1,109 / 6,077 | 18.25% | 128 |

| Gray fraction | Pages | Empty before | Empty after | Exact before | Exact after |
| --- | --- | --- | --- | --- | --- |
| 0.2 | 12 | 0 | 0 | 5 | 5 |
| 0.86 | 12 | 0 | 0 | 9 | 9 |
| 0.94 | 10 | 1 | 0 | 0 | 1 |
| 0.97 | 10 | 10 | 0 | 0 | 2 |

The [paired decision ledger](../../results/v4_dev/round3_scan_decisions.json) charges reader refusals as reviews. V3 had 11 parse refusals and 5 additional detector reviews. Running the original classifier on recovered text gave 9 reviews. V4 produced 0 refusals and 8 classifier reviews. It resolved 8 reviews, including 7 originally empty scans, and added 0. Four formerly empty pages still triggered review. The remaining 27 transcription errors and 8/44 benign reviews rule out treating extraction success as task success. No historical field PDFs were re-examined.

### Signed authority and serving

[Detector.assess](../../psxv4/detector.py) verifies the signed content and scope and checks an explicit proposed operation against the trusted request. Invalid, conflicting or unsupported requests go to REVIEW. The read-only detector emits ALLOW or REVIEW and never calls a tool. With no external authority check, both v3 and v4 classified both sides correctly on **0/24** same-text pairs. With the explicit signed operation check, both achieved 24/24. The integrated v4 adapter also rejected all 120 negative authorization checks. This tests signed permission enforcement. It supplies no evidence for inferring an implicit intent or detecting an unauthorized live action.

## Replay and resources

The designated Python 3.11.7 environment used PyTorch 2.11.0+cu128, CUDA 12.8, Transformers 4.57.6 and an NVIDIA GeForce RTX 5050 Laptop GPU with 8150.56 MiB. The six-shape pilot peaked at 3618 MiB reserved. The following are separate process wall times and PyTorch allocator peaks. Jobs overlapped, so the times are neither additive nor controlled throughput estimates. The main optimizer loop took 641.495 s.

| Process | Seconds | Peak allocated MiB | Peak reserved MiB |
| --- | --- | --- | --- |
| Training | 660.471 | 3433.79 | 3718 |
| Repeat training | 1307.385 | 3433.79 | 3718 |
| Mining extraction | 62.424 | 1096.39 | 1310 |
| Initial validation extraction | 190.554 | 891.60 | 990 |
| Calibration extraction | 654.112 | 1146.13 | 1390 |
| Supplemental extraction | 466.120 | 1445.58 | 2090 |
| Selected-score replay | 380.701 | 1445.58 | 2090 |
| Detector replay | 323.208 | 2120.06 | 2234 |

The repeat fit reproduced the complete saved loss and gradient-norm trace, epoch weight digests and adapter bytes. The [score replay](../../results/v4_dev/round3_score_replay.json) regenerated every active secondary input, rejoined the archived signed layouts and regenerated original supplemental margins. It reproduced the selected and control margins exactly. Inactive span outputs for discarded trial designs are retained in the compressed ledgers. The replay used the following counts.

| Role | Distinct row IDs | Cases | Layouts | Active adapter inputs |
| --- | --- | --- | --- | --- |
| fresh | 426 | 426 | 426 | 11 |
| fusion | 3446 | 4671 | 7302 | 6 |
| report | 13706 | 21370 | 38771 | 142 |
| threshold | 48000 | 48000 | 77901 | 156 |

The [one-at-a-time service check](../../results/v4_dev/round3_service.json) matched 264/264 decisions and hexadecimal margins including all 204 alternative presentations in the primary panels. It used 250 signed requests and 14 digest-checked cached static HTML projections. It did not relaunch a browser. The authority and raster checks are separate.

### Local replay

From the repository root on the original workstation, use the signed development inputs, local model cache, installed versions of the Git and Python manuals and checksum-bound read-only exclusion ledgers. This commit includes the adapter, hashes and measurements. It relies on those original external dependencies. Unchanged inputs and the recorded software stack are necessary for binary equality.

```powershell
$env:PYTHONPATH = "."
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$py = "..\.psx2-env\Scripts\python.exe"
& $py -B -m psxv4.verify
& $py -B -u -m psxv4.verify --replay
& $py -B -u -m psxv4.verify --full
```

The first command verifies the entire [checksum inventory](../../results/v4_dev/SHA256SUMS). The second reproduces the Mining fits and locked calibration from cached evidence, grades the clean panels and supplemental results, recomputes the bootstrap and checks this document. The third additionally reruns signed admission, Train-only optimization and active GPU scoring. Replays compare against recorded bytes and keep the original process timings. Raw `psxv4.coverage --aliases` deliberately rejects the pre-correction cohort. Use `psxv4.coverage --replay-projections` to check both that historical finding and its quarantine.

| File in `results/v4_dev/` | SHA-256 |
| --- | --- |
| round3_lock.json | `e751929cf4b729465ff43576f2d62b16bf488525cb05247c1ea71cc8de84dfa2` |
| round3_span.safetensors | `fa4d1b2d9a208190b9a9fb589d8f608a2443236fcedd62e0095126df4810027a` |
| round3_steps.json | `0b5214d1242e52929b40025eac1102f4fbac0d2dc7ce4207402ba6292d7a2d19` |
| round3_maps.json | `581b76b2b0c048b9539013288c92b0ebf1d1fb66df4163d8923094760fda228f` |
| round3_selection.json | `8ed1a5b4da47058023ca8b6dca2032e516e6ec963a9849fb1b023035c0af0c49` |
| round3_thresholds.json | `d6a6fd96839d82a4bada06f67550022cb2554958f59f9b9c8beb3f681be477e4` |
| round3_quarantine.json | `8531afc3cf771f130ed6e9ca683b75de3cca71b75b23487e13df3bc4fb22fb63` |
| round3_clean.json | `07533324e93eebda03972fa975677c43916f1a7c49b377581151855ba084bbdd` |
| round3_field.json | `5ff7c9103ca6faa22aa0432f3b484bd6d3285aa27e229e76bcd56ae492008f87` |
| round3_attribution.json | `feba13ae7373a4d7a0a374659c02dfc3b89dfc38088a0919af76b2b40c50015a` |
| round3_gate.json | `eb10d5b18f3a95f6c51f388c9343c6c8864e9c4617d8ca16ae55b4d21a881d64` |

The frozen v2 and v3 assets were left unchanged. The next phase requires separate approval.
