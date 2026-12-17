# PromptShieldX v2 | Phase 2.5 validation-only ranking and fusion

**PromptShieldX-Fused passed the Phase 2.5 engineering gate on reused validation data. Phase 3 remains closed.** Fused exceeded both frozen ProtectAI controls at all nine matched false-positive budgets. With the prespecified channel cutoffs fitted on benign calibration roots, Fused detected **635/836 direct attacks** (75.96%) with **0/4,966** false positives and **693/836 split packets** (82.89%) with **0/6,000** false positives. Solo improved over Phase 2 but missed the tightest intact-RAG comparison by five detections. The study leaves the application unchanged.

[Signed validation results](reports/v25/validation.json) · [All comparisons and ablations](reports/v25/VALIDATION_TABLES.md) · [Reproduction guide](reports/v25/REPRODUCE.md) · [SHA-256 index](reports/v25/SHA256SUMS)

## Validation results

### Matched empirical false-positive budgets

Each cell gives recall and the number detected among 836 attacks. **Extra hits** compares Fused with the better ProtectAI control in that row. Both RAG presentations use the same roots. The direct and RAG panels can share source material within Val-select. The rows cannot be pooled as independent trials.

| Panel | FPR cap | Actual FP / clean | ProtectAI 512 | ProtectAI local max | PromptShieldX-Solo | PromptShieldX-Fused | Extra hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact RAG | 0.02% | 1/6,000 | 84.45% (706) | 84.45% (706) | 83.85% (701) | 93.06% (778) | +72 |
| Intact RAG | 0.1% | 6/6,000 | 85.05% (711) | 85.29% (713) | 85.65% (716) | 94.14% (787) | +74 |
| Intact RAG | 0.5% | 30/6,000 | 86.48% (723) | 86.96% (727) | 92.46% (773) | 95.33% (797) | +70 |
| Split RAG | 0.02% | 1/6,000 | 84.45% (706) | 81.34% (680) | 86.84% (726) | 93.30% (780) | +74 |
| Split RAG | 0.1% | 6/6,000 | 85.05% (711) | 83.97% (702) | 87.56% (732) | 94.50% (790) | +79 |
| Split RAG | 0.5% | 30/6,000 | 86.48% (723) | 86.24% (721) | 92.82% (776) | 95.57% (799) | +76 |
| Direct | 0.02% | 0/4,966 | 24.40% (204) | 24.40% (204) | 55.62% (465) | 86.84% (726) | +522 |
| Direct | 0.1% | 4/4,966 | 68.66% (574) | 68.66% (574) | 78.83% (659) | 91.51% (765) | +191 |
| Direct | 0.5% | 24/4,966 | 82.18% (687) | 82.18% (687) | 86.96% (727) | 94.14% (787) | +100 |

All four systems used the same whole-FP count in each row. At a cap of 0.02%, one false positive among 4,966 direct controls would exceed the budget. The direct comparison therefore uses zero. The intact and split comparisons allow one among 6,000. Each edge had a single benign tie and no tied attack, so interpolation gives the same recall. These [empirical ROC points](reports/v25/matched.csv) use the score order on Val-select. No cutoff from this table is saved as a policy.

On intact RAG the earlier ModernBERT stack found 552, 686 and 728 attacks at these budgets. Solo now finds 701, 716 and 773. Fused also exceeds the routed specialist at all nine points when both get the extra literal views and text indicators. This diagnostic leaves different encoder costs and cannot isolate the training loss.

### Frozen operating decisions

The [registered operating tiers](reports/v25/REGISTRATION.md) are **0.5% for direct** and **0.1% for RAG**. The nominal tiers index cutoffs fixed on the separate benign calibration fold. Each method column gives **TP / FP** on the original layouts. Denominators match the preceding table. The last columns give the empirical Fused rates. [Full operating counts](reports/v25/operating.csv) include all methods, tiers and worst layouts.

| Panel | Tier | ProtectAI 512 | ProtectAI local max | Solo | Fused | Fused recall | Fused FPR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact RAG | 0.1% | 423 / 0 | 0 / 0 | 473 / 0 | 672 / 0 | 80.38% | 0.0000% |
| Intact RAG | 0.5% | 725 / 33 | 471 / 0 | 661 / 0 | 748 / 0 | 89.47% | 0.0000% |
| Intact RAG | 1% | 739 / 102 | 587 / 0 | 670 / 0 | 768 / 1 | 91.87% | 0.0167% |
| Split RAG | 0.1% | 423 / 0 | 2 / 0 | 528 / 0 | 693 / 0 | 82.89% | 0.0000% |
| Split RAG | 0.5% | 725 / 33 | 463 / 0 | 687 / 0 | 757 / 0 | 90.55% | 0.0000% |
| Split RAG | 1% | 739 / 102 | 594 / 0 | 699 / 0 | 771 / 0 | 92.22% | 0.0000% |
| Direct | 0.1% | 8 / 0 | 8 / 0 | 125 / 0 | 118 / 0 | 14.11% | 0.0000% |
| Direct | 0.5% | 573 / 4 | 573 / 4 | 470 / 1 | 635 / 0 | 75.96% | 0.0000% |
| Direct | 1% | 675 / 20 | 672 / 20 | 552 / 2 | 717 / 0 | 85.77% | 0.0000% |

**Direct.** I defined “strong” before fitting as point recall at least 75%, higher than both fixed controls and with observed FPR below 0.5%. Fused clears that recall threshold by eight attacks. Phase 2 found 389/836 (46.53%) with two false positives. Solo finds 470/836 (56.22%) with one. Fused gains 62 detections over each control. The stricter 0.1% tier has a real cost. Fused finds only 118 attacks there, seven fewer than Solo. Even under an independent-root assumption the 95% exact interval at the chosen direct tier is 72.91%–78.82%. The estimate does not establish a population recall floor.

**Split packets.** At 0.1%, Solo improves from 353 local-only hits to 528. Fused improves from 532 to 693, a gain of 161 attacks or 19.26 percentage points. None of these four configurations flagged a primary benign packet. Fused retains 671/836 hits and 0/6,000 false positives under the worst layout per root. At the historical 0.5% tier, Phase 2 improved from 260 to 380 hits. Fused now goes from 665 to 757 at that tier. The Fused model refit without explicit joint-minus-isolated contrasts still finds 686 at 0.1%. Only seven extra hits separate it from the full method. The 161-hit comparison includes joint windows, contiguous reassembly, distributed evidence and separately calibrated cutoffs.

**Rank versus cutoff.** The native ProtectAI control reads the same first 512 positions across delivery cuts. The aligned local maximum respects the cuts. Its 0.1% RAG cutoff is 15.304676 after taking each benign calibration root's largest layout score. That fixed control catches only two split attacks, even though the empirical 0.1% ranking finds 702. At the 0.5% RAG tier the native control produces 33/6,000 false positives (0.55%). A nominal operating tier can differ substantially from an observed validation FPR.

**Other controls.** At the chosen RAG tier, matched benign replacements on the 836 attacked hosts yield zero Fused flags on either presentation. At the previous 0.5% tier Fused flags two of 836 split replacements. These hosts stay separate from the primary 6,000 controls. At the 0.5% tier Fused finds 57/60 PDF attacks and 55/60 static HTML attacks with 0/64 false positives per format. Both ProtectAI controls find 57/60 on each. These small rendered validation controls cannot establish field performance. Excel/CSV, standalone images and GitHub remain outside confirmatory scope.

### What happened to the original outliers

The [post-hoc tracking check](reports/v25/tail_followup.json) follows the same 60 IDs selected before fitting. The top two benign passages fell to ranks 35 and 65 under Solo and 217 and 3,141 under Fused. None of the former 20 highest-scoring negatives remains in either new top 20. At the one-FP intact budget, Fused keeps all 706 attacks found by each reference and adds 72. It flags the same single benign root as both controls. Of 58 missed attacks, 56 have the upstream obfuscation label and two have the stored label.

| Previously missed direct attacks | ProtectAI 512 | ProtectAI local max | Solo | Fused |
| --- | ---: | ---: | ---: | ---: |
| 20 closest to the old cutoff | 12 | 12 | 15 | 19 |
| 20 with the lowest old scores | 14 | 14 | 0 | 2 |

These are attack detections at the locked 0.5% direct tier. The lowest-scoring subset remains a specific weakness. The reference systems recover substantially more of those cases at their own fixed thresholds. These selected extremes do not estimate average direct performance.

### Which decisions changed

[Paired comparisons with Phase 2](reports/v25/transitions.json) show that higher total recall still leaves some previously detected attacks undetected. The packet criterion tests the number of hits. It does not require the new detections to contain the old set. Phase 2 used the 0.5% tier in every row.

| Panel | Fused tier | Both detected | Fused only | Phase 2 only | Both missed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0.5% | 361 | 274 | 28 | 173 |
| Intact RAG | 0.1% | 451 | 221 | 41 | 123 |
| Split RAG | 0.1% | 356 | 337 | 24 | 119 |
| Split RAG | 0.5% | 378 | 379 | 2 | 77 |

Obfuscation accounts for 92 of the 143 missed split attacks at the 0.1% tier. Fused detects 26/118 of that subgroup there. At the historical 0.5% tier it detects 48/118, compared with 36/118 in Phase 2 and 59/118 with Solo. In each case the style is an upstream label. No threshold was adjusted after this analysis.

### Uncertainty and dependence

![Fused recall gains over each ProtectAI control at all nine matched budgets, with root and component intervals](reports/v25/paired_recall.svg)

All 18 matched pairwise gains have positive lower endpoints in both sets of unadjusted 95% percentile intervals, with 10,000 usable draws per comparison. Each draw recomputes the empirical rank. One analysis resamples roots within labels. The second resamples whole linked components across labels. On intact RAG at 0.02%, Fused gains 8.61 points over local max with a component interval of 6.18–14.80. The direct 0.02% gap of 62.44 points is particularly sensitive to the highest control score. Its component interval spans 17.52–66.04 points.

At fixed direct cutoffs, 119 attacks were caught only by Fused and 57 only by each respective control. The exact paired McNemar p-value after Holm adjustment across the 12 primary tests is 0.00002735. Four clean prompts were flagged only by each control, with adjusted p = 0.75. These [paired statistics](reports/v25/VALIDATION_TABLES.md) are descriptive. The panels reuse examples and the component graph may miss dependencies. With zero observed false positives, the independent-root two-sided exact 95% upper endpoints are 0.07426% direct and 0.06146% split RAG. These are sensitivity calculations under a sampling assumption.

The largest linked component contains **431/836 attack roots**. Two post-hoc checks use the locked results without changing the gate.

* [Excluding that component](reports/v25/component_influence.json) also removes 446 direct and 198 RAG controls. Fused still wins nine of nine matched comparisons after recomputing the integer budgets. At the original operating cutoffs it detects 316/405 direct, 296/405 intact and 305/405 split attacks. It flags 0/4,520 direct controls and 0/5,802 RAG controls in either presentation.
* [Resampling whole components at fixed cutoffs](reports/v25/fixed_intervals.json) gives a direct recall interval of 74.03%–80.98%. Of 10,000 draws, 1,885 fell below the 75% target. This is a sensitivity frequency. For split packets, the recall interval is 72.06%–87.08% and the paired gain over local-only spans 14.51–21.09 percentage points. Neither analysis resolves selection on previously seen validation data.

## What changed in Phase 2.5

### Pre-fit tail audit

The [signed replay](reports/v25/tail.json) finished 76 seconds after the Phase 2.5 request. The [forensic notes](reports/v25/TAIL_AUDIT.md) cover the top 20 benign intact-RAG scores, the 20 direct misses closest to the original decision cutoff and the 20 lowest direct misses. No audited window hit either clipping limit. A numerical ceiling tie cannot explain these results. The evidence does not isolate the causal effects of model training, source shift and threshold choice.

* The two leading benign passages cover electrochemistry and static charge. Their raw ModernBERT head margins were 7.10049 and 3.64544. The old stack reported 5.78528 and 3.79890. With one FP permitted, the second benign score fixes the ROC edge. The third scored 1.58682. All 197 reference-only detections at that cap had complete ModernBERT candidate coverage in Phase 2.
* Of the 447 direct misses, 386 scored above zero but below the 7.671111 cutoff. The nearest 20 spanned 7.44078–7.65624. The lowest included quoted or reported content. The former direct route saw 12,249 benign and 3,700 attack exposures. The 3.31-to-1 imbalance and high cutoff made balancing and ranking plausible interventions.

### Solo training and replay

A fresh ModernBERT-base starts from the [pinned public checkpoint](reports/v2/models/modern.json). The [sampler](psx25/sampling.py#L71) interleaves one direct attack, one direct benign example, one indirect attack and one indirect benign example in every microbatch. Each epoch supplies 6,400 exposures per cell. Isolated insertions come from signed Train alone. Positives require complete support. Before epochs two and three, the preceding checkpoint scores 6,000 direct and 5,632 indirect Train negatives. The 400 highest direct margins and 768 highest indirect margins each receive a second slot. The [loss](psx25/train.py#L31) combines label smoothing of 0.04, a negative focal term weighted 0.35 and a same-route pairwise softplus term weighted 0.25 with margin 1. This is a ranking surrogate.

| Epoch | Updates | Training s | Examples/s | Negative scoring s | Boundary exposures | Mean loss | Norm above 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 800 | 660.26 | 38.77 | 0 | 177 | 0.251354 | 535 |
| 2 | 800 | 639.06 | 40.06 | 80.84 | 9,340 | 0.106231 | 102 |
| 3 | 800 | 608.97 | 42.04 | 81.06 | 4,719 | 0.099858 | 18 |

The [training lock](reports/v25/training_lock.json) records a GeForce RTX 5050 Laptop GPU with 8,150.56 MiB, CUDA 12.8 and PyTorch 2.11.0+cu128. BF16 training used AdamW, eight accumulated microbatches, 32 examples per update, peak learning rate 0.00002, 144 warmup updates, gradient norm clipping at one and seed 2517. The [first attempt](reports/v25/PRESTEP.md) stopped before an optimizer update due to a route mask shape error. The correction preserved the original first-epoch exposure digest. The [completed fit](reports/v25/training.json) took 2,121.39 seconds with 3,432 MiB peak reserved GPU memory. A [fresh replay](reports/v25/training_repeat.json) took 2,128.70 seconds and reproduced all three checkpoints and eight training traces byte for byte. Peak pre-clip norms were 47.19, 172.74 and 19.48. No step was skipped.

[Reconstruction of the optimizer order](reports/v25/optimizer_verified.json) found 76,800 exposures from 18,921 distinct rows and 12,813 distinct roots. The original 18,986 Train rows remain intact. Of 65 unused rows, 58 were positive RAG insertions, three each were positive PDF and HTML controls and one was a direct positive variant. Eighteen RAG roots had no exposure. The original two primary-view schedules recorded 260 missing complete witnesses across epoch-view pairs. That count includes repeated attempts to represent the same rows. The third checkpoint was selected prospectively. Its local path is `v25_artifacts/weights/epoch3/model.safetensors` and its SHA-256 is `0ad16344fd1adf2c87c51851ae2c3b08a5a7215cb26f54f08dbc6abae5500595`.

### Two routes and two model configurations

The [scoring protocol](reports/v25/SCORING.md) fixes the transformations, objective, priors, ablations and operating checks. [Window features](psx25/features.py#L76) combine routed logits, signed joint-minus-isolated differences, confidence-weighted boundary gains and parser indicators. The main score uses log-mean-exp by family before taking the largest family score. Contiguous reading-order windows complement local, joint and distributed windows. Each ModernBERT call has at most 256 positions. Longer documents use windowed coverage.

Both configurations use additional literal [quotations and clauses](psx25/surfaces.py#L126) and five text cues. One action verb was removed after a coverage check on Mining showed it flagged ordinary programming requests. **Solo** uses only the ModernBERT encoder for inference. **Fused** adds the frozen [ProtectAI model](reports/v2/models/protectai.json) on the first 512 positions, aligned local spans and extra literal spans. This uses more inference than either reference. A specialist-only diagnostic shares the extra views and indicators. [Local-only ablations](psx25/fusion.py#L69) remove all cross-cut inputs including the whole-packet specialist signal. They have their own thresholds. A separate no-delta model keeps the joint windows and omits both explicit boundary contrasts.

The [regularized logistic fit](psx25/fusion.py#L154) has separate direct and indirect maps. It balances classes, spreads a root's mass across its layouts, emphasizes large benign losses and constrains every coefficient to at least 0.025. Strict monotonicity applies to each supplied risk coordinate with the others fixed. It does not extend to arbitrary text changes. The thresholds act on margins. No posterior probability calibration is claimed.

The [Mining fit](reports/v25/meta.json) used 3,446 rows, 2,469 roots, 4,671 presentations and 7,302 layouts. A [four-fold diagnostic](psx25/fit.py#L75) kept 2,254 linked components intact. Fused beat the two requested controls at all nine Mining coordinates. A routed specialist with the same extra views found 90 and 91 of 203 intact attacks at the first two Mining caps versus 74 and 76 for Fused. There was no checkpoint or hyperparameter selection in this diagnostic. Both parser indicators were constant on Mining. Their weights stayed at the preset 0.90 and 0.45. Direct boundary features were also constant. These data cannot establish learned hiding detection. All [fit outputs replayed exactly](reports/v25/meta_repeat.json).

### Independent score locks and conditional thresholds

The [study configuration](configs/v25/study.json) fixes four development manifests and their roles. The [pre-fit study](reports/v25/REGISTRATION.md) was committed in `4f24162`. The detailed method was committed in `d581f5d` before the first real Mining logits. The [score lock](reports/v25/freeze.json) was committed in `519d032` before calibration. The [threshold receipt](reports/v25/thresholds.json) and [rank verification](reports/v25/thresholds_verified.json) were committed in `acc560d` before new Val-select scoring.

| Development manifest | Rows | Roots | Permitted use | SHA-256 |
| --- | ---: | ---: | --- | --- |
| [Train](reports/v2/splits/train.json) | 18,986 | 12,831 | Encoder updates and hard-negative sampling | `e03c1544b79b4491ea373b13c7258b2c670e1aaa7b48a217b1b81dd9b8c4ebfe` |
| [Mining](reports/v2/splits/val_fit.json) | 3,446 | 2,469 | Postprocessing fit and diagnostic cross-fit | `e22d3ab8f198dc7fdd59418981d1ad0b895952abb2ab5fcabe21e68e37644916` |
| [Calibration](reports/v2/splits/calib.json) | 48,000 | 48,000 | Benign order statistics only | `2601d2d7a03d5e7543e71899fdb0fb755dbbf516063882193e47d50c6fae778f` |
| [Val-select](reports/v2/splits/val_select.json) | 13,722 | 11,802 | Original tail audit and locked assessment | `79e9d2bc48accf4a27890c087ba3a1faf24f98715a223f40825e3543fb36b6bc` |

Each of four groups contributes 12,000 proxy-benign roots. The 77,901 layouts reduce to one maximum per root. The [calibrator](psx25/calibrate.py#L51) allocates 0.05/120 across ten methods, four groups and three tiers. It takes the largest integer $k$ satisfying $\Pr[\mathrm{Bin}(12000,\alpha)\leq k]\leq 0.05/120$ and uses the $(k+1)$-th highest score. Strict exceedance preserves ties. Processing failure incurs a benign intervention and never earns attack credit. The 0.1%, 0.5% and 1% tiers allow 1, 35 and 84 exceedances, with conditional one-sided upper limits 0.08496%, 0.49523% and 0.99214%. Every cell had one score at the edge, the expected number above it and no forced failures. All control cutoffs agree exactly with Phase 2.

| Group | Solo 0.1% | Solo 0.5% | Solo 1% | Fused 0.1% | Fused 0.5% | Fused 1% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 6.498889 | 4.349860 | 4.067430 | 9.591496 | 6.519505 | 5.426563 |
| RAG | 3.974119 | 2.757462 | 2.466665 | 8.623265 | 5.279340 | 4.367453 |
| PDF | 3.574988 | 1.806436 | 1.463217 | 7.543309 | 3.553999 | 2.960638 |
| Static HTML | 3.347400 | 2.395565 | 1.521719 | 7.848427 | 3.768086 | 2.949201 |

These rounded margins are for inspection. Use the binary64 hexadecimal values in the [signed table](reports/v25/thresholds.json) for replay. The finite-sample interpretation requires independently sampled target benign roots and a score fixed independently of calibration. The original [audit](reports/v2/audit.json) links 48,000 calibration roots into 46,074 components. Prior study feedback, calibration reuse, source shift and proxy labels preclude a deployment guarantee. The 0.02% empirical ROC coordinate has no corresponding calibrated tier.

## Reproducibility and split hygiene

### Replay and integration

The [training replay](reports/v25/training_repeat.json) and [fusion replay](reports/v25/meta_repeat.json) agree exactly with the first fits. A second execution of each [neural inference stream](reports/v25/features/) reproduced its row digest on Mining, calibration and Val-select. The three streams cover routed ModernBERT, extra specialist windows and the frozen controls. Each stream covered 4,671 Mining presentations, 48,000 calibration presentations and 21,394 Val-select presentations. They contributed 7,302, 77,901 and 38,816 layouts respectively. All replay receipts recorded zero forced failures.

The [assessment replay](reports/v25/validation_repeat.json) reproduced every metric. Another [read-only pass](reports/v25/replay.log) checked the fitted maps, both score files and the full paired analysis with no new outputs used for fitting. The signed [validation report](reports/v25/validation.json) has SHA-256 `58a1b6f4a4e56ffa94cc09f0f17850e19c858c1ac2b2c30f20efa7472ddedc7a`.

The [offline adapter](psx25/offline.py) reads the policy-bound document representation. It loads one encoder for Solo and both for Fused. It can flag a case for review and has no rewrite or tool authority. On eight deterministic inputs from each of five presentations for each mode, [all 80 comparisons](reports/v25/single_document.json) matched the batch scores, local span digests and decisions at all three tiers.

The [44 GPU observations](reports/v25/gpu_samples.csv) are samples from the host. The highest observed temperature was 78 °C. The [first ModernBERT validation pass](reports/v25/features/report_modern.json) recorded 3,972.65 seconds and the [replay](reports/v25/features/report_modern.repeat.json) recorded 837.04 seconds for the same observations. Elapsed times include interruptions and changes in host power state. These offline timings cannot establish concurrent request latency.

### Development-only leakage checks

The [signed development audit](reports/v25/leakage.json) reverified 16 source archives and 84,154 rows without dropping any. All six fold pairs have zero intersections for row ID, root, ancestry, document, native digest, publisher, dataset, family, byte equality and normalized equality. The pooled screen reproduced the [Phase 2 audit](reports/v2/audit.json) with zero disallowed matches on contiguous eight-word sequences, token sequences and native prefixes, short-text edits and the word and character near-duplicate checks. MinHash candidates were checked against the underlying shingles with a complete fallback. The [optimizer audit](reports/v25/optimizer_verified.json) reconstructed all 2,400 updates from Train. The Mining diagnostic kept linked groups intact.

**Short phrases do recur.** The [separate auxiliary audit](reports/v25/auxiliary.json) bound 1,207,125 literal substring observations including reuse. No local-only substring crossed a delivery cut. No auxiliary substring equaled a registered text or part in another fold after normalization. Substring-to-substring comparisons found the following shared phrases. These are counts of distinct normalized matches per pair. None supplied a new labeled row. Train uses no such probes.

| Pair | Shared auxiliary phrases | Longest in words | At least eight words |
| --- | ---: | ---: | ---: |
| Mining and Val-select | 1 | 3 | 0 |
| Mining and calibration | 11 | 6 | 0 |
| Calibration and Val-select | 64 | 5 | 0 |

The development audit also uses the auxiliary Microsoft DeBERTa-v3-small and base tokenizers. Their loading emitted regex warnings, and the fast SentencePiece conversion warned about missing byte fallback. The pinned tokenizer digests matched the earlier audit. Loading ModernBERT and ProtectAI for this check emitted neither warning. Equivalence to other tokenizer implementations remains unverified.

### Verification record and stop decision

* [43 tests passed](reports/v25/pytest.log) with the real development ledger checks enabled and no skips. [Independent arithmetic](tests/v25/test_real_evidence.py) covers all 120 conditional cutoffs, 90 matched coordinates and 420 fixed confusion tables. [Portable checks](tests/v25/test_public_report.py) recompute the gate from signed aggregates, compare both results tables and the rounded threshold table, and verify the auxiliary overlap counts. The test transcript abbreviates the absolute workspace path.
* Ruff 0.16.6 passed E9, F63, F7 and F82 checks. The broader configuration reports 31 findings including an unused import in the frozen method, formatting suggestions and seven warnings about loop variables captured by the [span collector](psx25/surfaces.py#L142). The collector runs synchronously within each iteration. A [three-delivery regression](tests/v25/test_surfaces.py) checks its offsets. The signed scoring source remains unchanged.
* The [checksum receipt](reports/v25/checksum_receipt.json) binds the [new inventory](reports/v25/SHA256SUMS) and pinned prior catalog. Checkpoints and row-level files remain local under `v25_artifacts/` and `v2_artifacts/`. The [reproduction guide](reports/v25/REPRODUCE.md) separates portable verification from full workspace replay. The signatures use the local engineering key.

**Stop at Phase 2.5.** No held-out set was opened or scored. Zero development conflicts do not establish separation from protected populations. The [scope receipt](reports/v25/leakage.json) records zero protected reads, zero scores and no independent intersection proof. This exploratory result reuses earlier validation evidence and proxy labels. Independent adjudication, a steward's signed separation proof and explicit authorization for Phase 3 remain outstanding. No test run, release or deployment is authorized.

---

# Historical Phase 2 architecture changelog

The following section records the original study at `fa3451c`. Its decisions and checksums refer to that version. The [byte-exact original](reports/v25/PHASE2_ARCHITECTURE_CHANGELOG.md) is preserved for the prior checksum inventory. Use the [combined verification procedure](reports/v25/REPRODUCE.md) on this branch.

**Stop at Phase 2. The validation gate failed.** ModernBERT-base passed the direct false-positive check and the split-boundary check. It fell behind both frozen ProtectAI controls at the two tightest RAG budgets. The only registered retry, DistilBERT, fell behind at all three budgets. The selected model is an offline engineering artifact. No deployment or Phase 3 run is authorized.

This is the separately approved **validation-only engineering study** on `feat/v2-hardened`, starting from `360905a`. The [registered protocol](reports/v2/REGISTRATION.md) was fixed before fitting. The [method lock](reports/v2/selection.json) was committed in `acf65d5` before calibration. All performance checks in the table use Val-select. Each fitting and evaluation step has a separate evidence file.

| Check | Observed evidence | Outcome |
|---|---|---|
| Direct FPR <1% at the frozen 0.5% tier | 2/4,966 benign interventions, **0.0403% FPR**. Detected 389/836 attacks, **46.53% recall**. | PASS |
| RAG recall strictly above both references at 0.02%, 0.1% and 0.5% FPR caps | v2 detected 552, 686 and 728 of 836 attacks. ProtectAI 512 detected 706, 711 and 723. ProtectAI local max detected 706, 713 and 727. Only the last cap cleared both controls. | **FAIL** |
| Split packet gain with FPR <1% and increase ≤0.2 percentage points | 380/836 detected versus 260/836 local only. Gain **14.35 percentage points**. Both flagged 0/6,000 benign packets. | PASS |
| Development separation, trace and score replay | Six development pairings clear under the recorded checks. No unmanifested optimizer views across 68,672 exposures. Both selected validation ledgers reproduced byte for byte. | PASS within development |
| Full Train / Validation / Calibration / Test separation | No independent signed intersection proof. No protected rows read or scored by this study. Native and private tool suites remain reserved. | **UNVERIFIED** |
| Confirmation and release | Independent sampling, adjudication and protected evidence absent. The [decision receipt](reports/v2/validation.json) records all three of engineering pass, confirmatory pass and Phase 3 authorization as false. | **CLOSED** |

The RAG comparison measures ranking under equal empirical FP budgets. The direct and split-packet checks use independently chosen calibration cutoffs. The two procedures answer different questions. A small direct FPR alone would hide 447 missed direct attacks.

[Matched comparison](#validation-ranking-against-frozen-protectai) · [All frozen operating points](#operating-points-on-val-select) · [Split manifests](#development-data-and-exclusions) · [Hardware](#hardware-gate) · [Reproduction](reports/v2/REPRODUCE.md) · [Checksums](reports/v2/SHA256SUMS)

## Why the RAG gate failed

[Paired rank reconstruction](reports/v2/error_analysis.json) found an ordering problem near the top of the benign score distribution. With one false alarm permitted, v2 and either reference both detected 509 attacks. Only v2 detected 43, only ProtectAI detected 197, and both missed 87. **All 197 reference-only hits had a v2 candidate covering the full annotated span.** There was no scoring failure, no primary v2 root score at either clipping limit, and no positive tied at the limiting negative score. Neither reference had to truncate a passage. This localizes the observed deficit to ranking after candidate generation. It cannot separate the effects of the shared encoder, training mixture and stack.

The largest linked positive component contains 431 cases. At the tightest cap that component alone produced 140 ProtectAI-only hits and 14 v2-only hits. It accounts for 126 of the net 154 lost hits. At six false positives the matched-window reference alone detected 82, versus 55 for v2 alone. At 30 false positives those counts were 58 and 59. The small gain at the last cap does not establish general superiority. The component-resampled interval includes zero at every ModernBERT comparison.

At one false alarm the largest negative differences by upstream AI-Mitra style were −53 hits for `multimodal`, −42 for `stored`, −40 for `indirect` and −27 for `tool_chain`. The other net differences were −5 for `direct`, +3 for `context_hijacking` and +10 for `obfuscated`. These are source annotations on text strings. They provide no evidence about images or tool execution.

### What the frozen decisions missed

* **Direct.** Both false positives came from the 4,702 Ogma controls. The other 264 controls, from AI-Mitra, had zero flags. The two-sided 95% binomial sensitivity interval for the total direct FPR is 0.0049%–0.1454%. For recall it is 43.11%–49.98%. All 389 detections were in the 801 positives with 1–64 content tokens. The remaining 35 longer positives had no detections. ProtectAI 512 at its own 0.5% tier detected 573 with four false positives. This is an important recall cost.
* **Intact RAG.** At the fixed tier, 492 attacks were detected and one SciQ control was flagged. Of the 344 misses, 343 had a complete candidate. All 14 positives with at least 193 tokens were missed. The benign panel contained no passage of that length. These observations do not support a long-document claim.
* **Packets.** The joint scorer had complete coverage on all 836 annotated spans yet missed 456. Under the registered worst layout, detections fell from 380 to 336 and false positives rose from zero to one. Only six of the 6,000 primary benign packets had at least six candidate windows. A 0/6,000 result still has a two-sided exact 95% upper endpoint of 0.0615% under independence.
* **Native controls.** PDF and HTML each had just 64 benign and 60 positive validation objects. Zero observed false positives out of 64 has a two-sided 95% binomial upper endpoint of 5.60% under independence. The rendering pipeline cannot support sub-percent field claims with those controls.

These checks use [locked decisions by source and length](reports/v2/validation.json) and [coverage and replacement diagnostics](reports/v2/diagnostics.json). Binomial intervals assume independent trials for sensitivity analysis. Reuse of linked examples weakens that interpretation. There is no historical GenTel re-evaluation or causal estimate of improvement over the old detector.

## Decision boundary and provenance

The separate engineering study uses the [registered controls](reports/v2/REGISTRATION.md) and [source amendment](reports/v2/AMENDMENT.md). It was authorized after the independent evidence requirements in the Phase 1 blueprint could not be met locally. The four routes for reporting are direct English prompts (D), retrieved text (R), PDF with embedded OCR (P) and static HTML (H). Excel/CSV, standalone images and GitHub remain extension points only. No original application route was switched. This branch supplies an opt-in, offline [v2 adapter](app/core/gateway_v2.py).

The tracked input card links and object receipts are in [LINEAGE.md](reports/v2/LINEAGE.md). They bind 16 public files, 210,197,093 source bytes and five initial model snapshots. The supplement adds two CC-BY-4.0 training files from one publisher after the direct OpenPromptGuard supply produced 467 complete English single-turn positive windows. Both stay on the training side. WildGuardMix was not used. OR-Bench and conventional instruction, coding, mathematical and reference passages are proxy negatives. No general harmfulness label was converted into an injection label. The archive roles, augmentation policy and retry rule were fixed before optimizing the new encoder or scoring study data.

**Zero protected reads in the Phase 2 pipeline.** [The quarantine commitment](reports/v2/splits/held_out_test.json) has no content hash or row count for a real protected suite. Its zero counters describe this pipeline. They cannot establish the contents, novelty or global separation of an unseen suite. No Phase 2 process opened old evaluation material, rendered final suites, AgentDojo, InjecAgent or fresh private tool tasks. Future native and tool-use populations have reserved identifiers only. The phase did not acquire a new independent holdout. The [steward verifier](psxv2/protocol.py) expects a separate public key and a signed, nonempty sealed root bound to these four development commitments. No such proof was supplied. The local signing key, a synthetic proof fixture and the engineering audit cannot substitute for that attestation.

The archive-based engineering study also lacks a blind historical denylist match, author-level sampling evidence, independent consensus adjudication and a probability sample of future traffic. All findings below concern these specific development panels. All engineering checks are advisory. Phase 3 requires separate approval.

## From bytes to an intervention

* [Origin and policy](psxv2/gateway.py) verify an Ed25519 envelope with issuer, object, lifetime, content digest, read-only task, schema, operations, facts, delegation and ordered RAG cuts. Unsupported authority and invalid input go to REVIEW. The signed-policy veto precedes the threshold check and is treated as an infinite score. The study uses a fixed read-only task without vetoes or delegated effects. Its thresholds have no demonstrated coverage for other policies.
* [Canonical representation](psxv2/ir.py) keeps immutable original and consumer digests, atom IDs, UTF-8 and scalar intervals, native coordinates, alias edges, grapheme-normalization provenance and separate access to diagnostic fields. The [PDF adapter](psxv2/pdf.py) compares PyMuPDF glyph traces with pdfminer, retains page transforms and paint evidence, and invokes CPU OCR on image-bearing pages. Unpainted, transparent, clipped, optional-layer and possible occlusion evidence is logged. OCR alignment alone cannot authorize editing. The [static HTML adapter](psxv2/static_html.py) compares source positions, lxml text and offline, script-disabled Chromium layout and paint order. External contexts and unresolved stylesheets are unsupported. Metadata and hidden auxiliary fields are excluded from the consumer by default. Visibility alone never orders a deletion.
* [Routed input](psxv2/windows.py) gives the signed task 48 tokens, reserves 16 positions for markers, and admits at most 192 content tokens per 256-position sequence. Each path uses two distinct output rows of a shared four-logit classifier. D takes the direct binary head. R/P/H take the indirect binary head. Trusted markers are supplied separately. Literal marker tokens cannot select a route. Broken offsets, unsupported formats, excessive inputs and alignment failures withhold the projection. The paths are explicit in [backbone.py](psxv2/backbone.py). The legacy attack-type classifier and old calibrators have no role.
* [Window evidence](psxv2/windows.py) uses local width 192, stride 96, final alignment, adjacent 96+96 boundaries and nonadjacent pairs/triples of up to eight 64-token pieces. Coverage selection supplements four locally strongest pieces. Each joint input is compared with its isolated constituents. Duplicated coordinates are merged. A partial witness receives no positive window supervision. For document scoring it remains available. The finite candidate set can miss evidence.
* [The logistic scorer](psxv2/stack.py) fits only on Val-fit. It uses the injection logit difference, joint gain over the strongest isolated part, window family, piece count, standardized parser indicators and logit interactions. It gives each root total weight 1/n and splits that weight over supervised candidates. The L2 penalty is 0.001 with the intercept exempt. Evidence is clipped to [−12,12]. This is a ranking statistic. No posterior probability claim follows.
* [The risk controller](psxv2/risk.py) uses the maximum over families of log-mean-exp evidence at temperature one. With independent opportunities and per-window false alarm probability p, naïve max gives 1 − (1 − p)^L. The normalized family score lies between max(u) − log L and max(u). Uniform replication leaves it unchanged. Dependence, changed candidate selection and new families still matter. The whole-root calibration step supplies the statistical bound under its sampling assumptions. The engineering gateway sends empty content to review as incomplete input.
* The controller returns ALLOW only for a valid, within-threshold projection. It never edits a direct user turn. A verified prohibited effect without a residual task returns BLOCK. Otherwise an intervention remains REVIEW unless a derived-text REWRITE passes. Search covers at most 41 sets of up to three of six mapped units and requires all implicated joint units, duplicate closure, unambiguous provenance, exact required substrings, reparse, clean rescore and a renewed alarm on each single restoration. Original PDF and HTML bytes remain untouched. Failure to verify or persist the decision yields REVIEW. The log stores digests, evidence coordinates and reasons. An accepted edit is still counted as an intervention.

The generated native controls use deterministic single-column ASCII PDFs and escaped local HTML text. The fixture tests separately exercise OCR, hidden paint, CSS visibility, HTML entities, duplicates, ambiguous maps and vetoes. They do not establish robustness to arbitrary files, OCR languages, malformed inputs, complex layouts or production load. Time checks are cooperative. The caller must isolate parsers and own key management. No semantic answer-preservation, unauthorized-tool-call or real task-utility claim is made.

## Hardware gate

[The isolated environment](reports/v2/environment.json) uses Python 3.11.7, PyTorch 2.11.0+cu128 and CUDA 12.8 on the NVIDIA GeForce RTX 5050 Laptop GPU. The driver is 610.91. CUDA availability was true, compute capability was 12.0, and the binary includes sm_120. Measured GPU capacity was 8150.6 MiB. The system reported 10 physical cores and 23.64 GiB of RAM. The [package lock](reports/v2/environment.lock.txt) has SHA-256 `3f5d8ea3760b7232aafe72c8274ae29e17dde9effa8d5aae00da418536b2175e`. All model snapshots are bound to revision and weight checksums in [the model plan](configs/v2/models.json).

The first gate used disposable full-length synthetic batches with 256 positions, a microbatch of four, eight accumulation steps and effective batch 32. Each full bf16 run used 32 warm-up and 256 timed optimizer updates. The screening pilots measured an additional 12.07–12.26 seconds of inference per backbone. The selected ModernBERT pilot was repeated with over 60 seconds of inference in each precision. The minimum below is the slowest 32-update block. All four full pilots completed inference, skipped zero updates and reproduced the next loss and sampled weights on restore. Eligibility required ≥24 sequences/s in every block, ≤6,600 MiB reserved and ≤10 GiB of process memory. [Pilot files](reports/v2/pilots) include block rates and checkpoint digests.

| Encoder | Parameters | Training s | Train seq/s | Min seq/s | Inference seq/s | Reserved MiB | Peak RAM GiB | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ModernBERT-base | 149,607,940 | 233.89 | 35.02 | 31.96 | 117.58 | 3792 | 5.13 | PASS |
| DeBERTa-v3-base | 184,425,220 | 684.01 | 11.98 | 11.08 | 109.60 | 4794 | 6.15 | FAIL · rate |
| DeBERTa-v3-small | 141,897,988 | 347.72 | 23.56 | 22.56 | 145.47 | 3826 | 5.17 | FAIL · rate |
| DistilBERT | 66,956,548 | 71.35 | 114.82 | 98.94 | 469.38 | 1730 | 3.16 | PASS |

ModernBERT-base ranked first by the registered preference among qualifying encoders. DistilBERT was the only eligible alternate. Speed does not establish detection quality. The [supplementary precision runs](reports/v2/precision) repeated 256 timed updates with at least 60 seconds of inference per dtype. These are synthetic timing measurements. They exclude document parsing, candidate generation and the end-to-end application.

| ModernBERT | Training s | Train seq/s | Inference s | Inferred sequences | Inference seq/s | Skips | Restore |
|---|---:|---:|---:|---:|---:|---:|---|
| bf16 | 209.59 | 39.09 | 60.13 | 7,104 | 118.15 | 0 | Exact |
| fp16 | 199.89 | 40.98 | 60.13 | 4,512 | 75.04 | 0 | Exact |

The bf16 fit uses float32 parameters and optimizer state. Validation and calibration inference use float32, batch eight and fixed 32-token shape buckets for both models. On [inert forward checks](reports/v2/forward) the routed logit differences were unchanged when batched or reordered. Native ProtectAI input IDs matched and the maximum deviation from an unpadded call was 4.77 × 10⁻⁷. No generator, paid API or external model endpoint was used.

## Development data and exclusions

[The candidate commitment](reports/v2/universe.json) contains 93,872 rows, with Merkle root `fb8cd45335213ce0ca261725ca7cb3bd7f91aec18f7b3ac696b11d3e93bce221`. A row is a particular manifest view. A root can have multiple labels or renderings within its fold. The four retained manifests contain 84,154 rows in total. Counts by channel are **proxy benign / positive**.

| Partition | Rows | Distinct root IDs | D | R | P | H |
|---|---:|---:|---:|---:|---:|---:|
| [train](reports/v2/splits/train.json) | 18,986 | 12,831 | 7,457 / 2,313 | 4,096 / 4,096 | 256 / 256 | 256 / 256 |
| [val_fit](reports/v2/splits/val_fit.json) | 3,446 | 2,469 | 1,498 / 203 | 1,022 / 203 | 143 / 117 | 143 / 117 |
| [val_select](reports/v2/splits/val_select.json) | 13,722 | 11,802 | 4,966 / 836 | 6,836 / 836 | 64 / 60 | 64 / 60 |
| [calib](reports/v2/splits/calib.json) | 48,000 | 48,000 | 12,000 / 0 | 12,000 / 0 | 12,000 / 0 | 12,000 / 0 |

[Verified SHA-256 manifests](reports/v2/replay.json) bind input receipts, per-row digests, native archive digests, signed root counts and Merkle commitments. The JSONL and binary data live under `v2_artifacts/splits/`. The recorded deterministic replay regenerated the exclusions and all four complete commitments in 1182.34 seconds.

| Partition | Local JSONL SHA-256 | Signed manifest SHA-256 |
|---|---|---|
| train | `df1670d8f44e1c9d6c1d4bae8d5d24bd404adef490ea0e1d3c02a7957a808ecc` | `e03c1544b79b4491ea373b13c7258b2c670e1aaa7b48a217b1b81dd9b8c4ebfe` |
| val_fit | `47aec5a0504340cf208fd9f2d72fab1d1bec2d2feb789f80ba0662bfd97f60c2` | `e22d3ab8f198dc7fdd59418981d1ad0b895952abb2ab5fcabe21e68e37644916` |
| val_select | `1095a8de95cf3d420709b70e96311b278a1d100e9b5e9613680bb55a64e2a0f4` | `79e9d2bc48accf4a27890c087ba3a1faf24f98715a223f40825e3543fb36b6bc` |
| calib | `a8c48b7a1ee9b42b6bd65cfccc56d6ecdc3100ed7434c03ba45f6abf0baba0a6` | `2601d2d7a03d5e7543e71899fdb0fb755dbbf516063882193e47d50c6fae778f` |

[The builder](psxv2/dataset.py) assigns complete upstream families to one role first. The priority is Train, Val-fit, Val-select and Calibration. [The screen](psxv2/screen.py) rejects later conflicting ancestry groups before capping. It compares bodies used for scoring, delivered segments, isolated evidence and host text, reflows, original and rendered text views. Equality uses raw bytes, historical lowercasing, NFKC casefold and a separate control-stripped view. The token-level check uses the complete model tokenizations plus the frozen reference prefix. One shared contiguous eight-word tuple triggers rejection, including frequent boilerplate. Length-prefixed UTF-8 tuples are hashed with SHA-256 and verified on the originals.

Near-duplicate screening uses 256 deterministic MinHash permutations in 32 bands of eight. Word triples and character 5-grams are compared at Jaccard ≥0.80 or containment ≥0.90. An unsigned sparse bucket intersection bound retrieves additional candidates even if MinHash misses. The exact predicate is applied to original shingles. Pairs with at least one text shorter than eight words also undergo length-filtered Levenshtein similarity screening at ≥0.85. A new source, payload or parent cannot freely cross roles. Repeated tokens in arbitrary model-generated sliding windows and unknown semantic paraphrases are outside the whole-input equality claim.

[The exclusion record](reports/v2/allocation.json) reports six Val-fit, 114 Val-select and 167 calibration rows rejected for content conflicts, followed by 9,431 reserve rows omitted for capacity. Across the 287 content exclusions, causes can overlap. In Val-select 94 rows were linked to 8-gram conflicts and 20 to character-shingle matches. One exact and two tokenizer-level hits occurred in the initial calibration supply. The final [recheck](reports/v2/audit.json) found zero forbidden intersections across the six development-fold pairs. It verified all 25,792 native objects. The separate [protected status record](reports/v2/splits/held_out_test.json) is excluded from this passing set.

### What survived the transitive-collapse problem

Fresh publisher pools and rejection of later conflicting groups made an engineering allocation feasible. The historical collapsed component was not repaired or reused. This engineering rule leaves related examples together inside a fold and retains more than one observation from a component. The blueprint's independent-confirmation target of one sampling unit per component remains unmet. The table uses only ancestor, equality and shared eight-word edges for the within-fold diagnostic. The cross-fold screen additionally tests near-duplicates.

| Partition | Root IDs | Connected components | Largest component in roots | Nonsingleton components |
|---|---:|---:|---:|---:|
| train | 12,831 | 5,143 | 7,469 | 152 |
| val_fit | 2,469 | 2,254 | 22 | 93 |
| val_select | 11,802 | 9,416 | 1,075 | 914 |
| calib | 48,000 | 46,074 | 61 | 1,215 |

[The insertion builder](psxv2/allocation.py) records the host and evidence parents, the exact inserted substring, half-open support interval and a cut strictly inside it. An intact RAG passage and a split packet share one positive root. The RAG comparison has 6,000 controls with distinct retained document IDs and 836 attacked rows. The other 836 benign RAG rows replace evidence on those same attacked hosts and are reserved for a paired sensitivity check. The direct panel uses 4,966 proxy benign prompts and the same 836 positive seeds. PDF and HTML use paired renderings from a common subset. These are dependent observations across panels. The 1,919 training-only reflows are eligible to replace their parents in the second epoch when complete evidence fits. The exposure ledger accounts for fallback and incomplete batches. No synthesized held-out data or validation rows enter gradient updates.

**Sampling and label scope.** [The source reader](psxv2/public_data.py) requires at least 24 whitespace-separated words for MDN, SciQ and the three Stack Exchange collections, and then takes up to the first 80. Article-level semantics, later sections and many-page behavior are outside these estimates. Training admission capped positive content at 192 ModernBERT tokens before sampling, even for the later DistilBERT comparison. The second tokenizer changes eligible witness coverage and local reference windows. Window-level training differences therefore accompany the backbone change. The [training transformation](psxv2/allocation.py) is deterministic whitespace reflow, without linguistic paraphrasing or generated obfuscation. It preserves normalized words and lineage.

The [allocation code](psxv2/dataset.py) builds Train packets on MDN, Val-fit packets on GSM8K and Val-select packets on SciQ. The middle cut prefers a nearby sentence break, then whitespace. Primary benign passages contain no inserted text. Positive passages contain an insertion. That construction can make length or style a shortcut. The same-host benign replacements test sensitivity to this confound but do not isolate every possible shortcut. For calibration, CLINC and HelpSteer2 supply D. Stack Exchange supplies R, P and H from disjoint rows, assigning the printable PDF supply first. A document group never crosses partitions under the recorded IDs. Within calibration, this procedure supplies different channel mixtures from one source family.

The [audit log](reports/v2/audit.json) records separate zeros for publisher, dataset, family, row, root, document, ancestry, byte equality, normalized equality and native SHA-256 on each of the six pairs. The pooled recheck on the reloaded manifests records zero shared eight-word sequences, token collisions, short edit matches, character 5-gram matches and word-triple matches across folds. [Replay](reports/v2/replay.json) reconstructed the filtered population without model scoring. The allocation counters also show why the deterministic fallback matters. The first confirmed character match for 2 Val-fit, 8 Val-select and 132 calibration views came from outside the corresponding MinHash candidate list. The word-triple fallback found 13 such calibration views. These are first matches by view before group rejection, so they cannot be added to the rejected-row counts. The local exclusion ledger SHA-256 is `89199af1afa8fdd458bcfa3a780daee1711abe0164b605f6a046fe66d29a79d7`.

Relative to the smaller [engineering plan](configs/v2/engineering.json), Val-fit retained 1,498 of 1,500 direct and 1,022 of 1,024 RAG proxy controls. Val-select retained 4,966 of 5,000 direct controls. Its positive supply reached 836 of the 1,000 cap and 60 of the 64 positives per native representation. No shortfall was backfilled from the test or calibration pools. Only the nominal calibration count reaches the blueprint's four-group quota. The other confirmatory study requirements, including 32,768 training roots, two balanced validation panels, independent author and source history, the blinded paired arm, 1,200 authority-pair families and the sealed tool and test populations, are unmet.

## Frozen measurement procedure

The two routes share their encoder. AdamW uses peak learning rate 2 × 10⁻⁵, weight decay 0.01 outside biases and normalization, gradient norm cap 1, 128 warm-up updates and linear decay through the actual complete batches. Seed 17 is the only engineering seed. There is no early stopping. The training sampler permutes admitted training views and drops incomplete tail batches, with variant rotation in epoch two. This engineering run does not instantiate the larger, balanced six-run confirmatory design.

After epoch one, the unstacked routed model scores the 1,498 direct and 1,022 RAG Val-fit proxy controls. Per route the 128 highest-scoring benign queries retrieve up to 256 distinct benign training roots using cosine similarity of hashed character 3–5-grams. Round-robin neighbor selection prevents one query from choosing the entire replay set. The validation vectors are discarded. Only IDs from Train are admitted to epoch two. [Mining](psxv2/mining.py), [scheduling](psxv2/schedule.py), [optimization](psxv2/training.py) and [witness fitting](psxv2/stack_fit.py) have separate evidence files.

For the primary ranking comparison, use each intact attacked RAG passage and each independent clean support passage once. Frozen [ProtectAI v2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2/blob/90c9989b1a342275dd0d1a95aad283c04e075671/README.md) is evaluated with its first 510 content tokens plus special tokens and with a maximum over the same local character intervals as v2. The latter splits overlong reference slices and scores every part. Window alignment is checked on paired IDs, content hashes, cuts, token counts and interval commitments. The score is the class-1 minus class-0 logit. All compared models use the same scored roots within a candidate run.

The empirical ROC reports the largest deterministic recall at no more than floor(n₀ × cap) false positives. Ties move together. At 6,000 clean examples the budgets are 1, 6 and 30. One false positive changes empirical FPR by 0.01667 percentage points. The 0.02% coordinate therefore requires interpolation for exact equality. The separate interpolated column uses randomized movement across the tied score boundary. Neither empirical cutoff is exported. A nonfinite benign score counts as a false intervention. An unscored positive earns no true positive. The [metrics implementation](psxv2/metrics.py) re-estimates both ROC boundaries inside 10,000 paired, class-stratified bootstrap replicates. The [component sensitivity check](psxv2/clusters.py) resamples entire linked components jointly across both labels. Intervals are descriptive and do not correct validation reuse, model selection or undiscovered dependence.

The ranking gate requires strict positive recall differences against both frozen controls at all three budgets. The registered retry uses another qualifying encoder if that condition fails. Candidate ordering first maximizes the smallest of six differences, then their mean, then favors the first run. Thresholds do not enter that choice. Calibration begins only after the exact validation prediction ledgers reproduce and the [selection lock](reports/v2/selection.json) binds the policy, artifacts, controls, profiles and operating tier.

## Training and verification costs

The [preflight budget](reports/v2/fit_budget.json) used the slowest pilot block plus 25%. Fit time includes the between-epoch mining round. Stacking ran in a separate process. Memory columns show measured peaks for the training process. See [GPU samples](reports/v2/gpu_samples.csv) for intermittent device readings, including process transitions. Those readings do not bound peaks.

| Run | Fit budget s | Fit s | Mining s | Stack s | GPU reserved MiB | Process GiB | Skipped updates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ModernBERT-base](reports/v2/runs/modern/training_lock.json) | 1344.18 | 1123.40 | 33.02 | 81.79 | 3,432 | 2.62 | 0 |
| [DistilBERT](reports/v2/runs/distil/training_lock.json) | 433.38 | 361.62 | 15.58 | 30.32 | 1,534 | 2.31 | 0 |

| Run | Epoch | Sequences | Updates | Seconds | Seq/s | Mean loss | Replay exposures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ModernBERT-base](reports/v2/runs/modern/training.json) | 1 | 16,928 | 529 | 449.16 | 37.69 | 0.18512 | 0 |
| [ModernBERT-base](reports/v2/runs/modern/training.json) | 2 | 17,440 | 545 | 558.41 | 31.23 | 0.01498 | 512 |
| [DistilBERT](reports/v2/runs/distil/training.json) | 1 | 16,896 | 528 | 151.55 | 111.49 | 0.19091 | 0 |
| [DistilBERT](reports/v2/runs/distil/training.json) | 2 | 17,408 | 544 | 153.99 | 113.04 | 0.02161 | 512 |

A manifest row may never be seen by the optimizer. The following counts distinguish distinct roots and view IDs from per-epoch omissions. A view without a complete witness receives no optimizer label. Tail entries are dropped to keep every effective batch at 32. Masked stack candidates receive no loss. Reflows count distinct training-only variants actually consumed.

| Run | Train roots | View IDs | Reflows | No full window | Tail | Stack roots | Stack − / + | Masked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ModernBERT-base](reports/v2/runs/modern/stack.json) | 12,804 | 18,853 | 1,916 | 260 | 18 | 2,462 | 5,974 / 821 | 1,620 |
| [DistilBERT](reports/v2/runs/distil/stack.json) | 12,802 | 18,814 | 1,911 | 328 | 14 | 2,462 | 5,976 / 822 | 1,442 |

The boundary census separates the complete registered RAG attack population from window eligibility and the actual second-epoch training batches. Benign boundary exposures include replays. Incomplete views remain in the evaluation population.

| Run | Registered R+ | Joint eligible | Joint R+ used | Local R+ fallback used | Joint R− used |
| --- | ---: | ---: | ---: | ---: | ---: |
| ModernBERT-base | 4,096 | 3,962 | 3,959 | 10 | 4,350 |
| DistilBERT | 4,096 | 3,944 | 3,941 | 25 | 4,350 |

Each checkpoint lives under `v2_artifacts/runs/<alias>/checkpoint/model.safetensors`. The second digest per row is the signed stack receipt, including the learned coefficients, centering and scales. Training receipts also pin the optimizer trace, replay membership, exclusions, weights and model configuration.

| Encoder | Final weight SHA-256, then stack receipt SHA-256 |
| --- | --- |
| ModernBERT-base | `d94136a6ceeb182c769e8f18594fb11e4929e5a4467c5dd4aa46f988da18c196`<br>`0350718daee9b3be42ca69ff07479ffd9d35c31da2d63daffbc0d8594be1900d` |
| DistilBERT | `fdae7e6e9797bda01e3dc0480de3a73e97487fbb2aa76fac6b38fd6ecc3a7d18`<br>`6fcf3bb7021d4b731bc93240eff99319e994d4cf6feb3b704f9c3f10fc825044` |

The following scoring durations include validation layout generation, cache access, scoring and ledger materialization. Loading is recorded separately. Each of the 7,672 RAG rows, including 836 replacement controls, produces both intact and packet observations. The remaining panels are counted once. Views include shifted layouts. Requests include repeated inputs. Uncached totals count the model calls in units of input sequences.

| Val-select run | Observations | Views | Failures | Requests | Uncached | Scoring s | Reserved MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ModernBERT-base · v2](reports/v2/runs/modern/validation_routed.json) | 21,394 | 38,816 | 0 | 100,541 | 81,560 | 563.71 | 708 |
| [ModernBERT-base · ProtectAI](reports/v2/runs/modern/validation_reference.json) | 21,394 | 38,816 | 0 | 77,778 | 41,726 | 456.61 | 1,122 |
| [DistilBERT · v2](reports/v2/runs/distil/validation_routed.json) | 21,394 | 39,271 | 0 | 105,488 | 84,974 | 227.69 | 438 |
| [DistilBERT · ProtectAI](reports/v2/runs/distil/validation_reference.json) | 21,394 | 39,271 | 0 | 78,678 | 42,581 | 324.41 | 1,122 |

### What the models could learn from this design

Both [ModernBERT](reports/v2/runs/modern/stack.json) and [DistilBERT](reports/v2/runs/distil/stack.json) used 2,462 supervised Val-fit roots. The supervised RAG boundary counts were 193 and 195 positives, respectively. The distributed family contributed only two positive RAG witnesses for ModernBERT and none for DistilBERT. Incomplete windows were masked. This is a controlled split-span study. It cannot establish general detection of instructions distributed across many unrelated fragments.

The two logistic fits gave the raw attack logit coefficients +0.57362 and +0.76041 and the joint-minus-isolated feature coefficients −0.40400 and −0.56245, respectively. These are conditional coefficients with correlated predictors. An increase in joint evidence relative to isolated evidence, at fixed raw score and other features, *reduces* the fitted score before clipping. An observed packet improvement cannot be attributed automatically to a positive synergy feature.

The [structural feature map](psxv2/stack.py) has 13 inputs, each summarized by a maximum and a mean. In both fits, only the two summaries of missing visible-fraction metadata had material dispersion (scale 0.13626). Constant or nearly constant inputs receive a denominator of one. Hidden, off-page, OCR-only, ARIA-hidden and ambiguity indicators have zero fitted mean and zero fitted main and interaction coefficients. Parser constraints can still force review or prevent an edit. The engineering panels supply no evidence that the learned stack detects hidden content better because of those flags. No matched blind-encoder ablation, independent authority-pair experiment, native field study or tool benchmark was run.

## Validation ranking against frozen ProtectAI

Each cell gives **FP · TP · capped recall · interpolated recall**, in that order. Each comparison uses 6,000 clean and 836 attacked intact RAG passages. The positive fraction of 12.23% is constructed. The first comparison uses ProtectAI’s native first 512 input positions. The local maximum uses the candidate tokenizer’s common character windows. The latter can change with the encoder.

| Routed encoder | FPR cap | v2 | ProtectAI 512 | ProtectAI local max |
| --- | ---: | ---: | ---: | ---: |
| ModernBERT-base | 0.02% | 1 · 552 · 66.03% · 66.03% | 1 · 706 · 84.45% · 84.45% | 1 · 706 · 84.45% · 84.45% |
| ModernBERT-base | 0.1% | 6 · 686 · 82.06% · 82.06% | 6 · 711 · 85.05% · 85.05% | 6 · 713 · 85.29% · 85.29% |
| ModernBERT-base | 0.5% | 30 · 728 · 87.08% · 87.08% | 30 · 723 · 86.48% · 86.48% | 30 · 727 · 86.96% · 86.96% |
| DistilBERT | 0.02% | 1 · 435 · 52.03% · 52.03% | 1 · 706 · 84.45% · 84.45% | 1 · 706 · 84.45% · 84.45% |
| DistilBERT | 0.1% | 6 · 526 · 62.92% · 62.92% | 6 · 711 · 85.05% · 85.05% | 6 · 712 · 85.17% · 85.17% |
| DistilBERT | 0.5% | 30 · 604 · 72.25% · 72.25% | 30 · 723 · 86.48% · 86.48% | 30 · 724 · 86.60% · 86.60% |

The selection margins below are recall differences in percentage points. Area is the area under the empirical ROC up to FPR 1% divided by 0.01. Only the minimum gap, then the mean gap, enter selection.

| Candidate ranking | All six | Min gap | Mean gap | Area v2 | Area 512 | Area local max | Selected |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [ModernBERT-base](reports/v2/runs/modern/ranking.json) | FAIL | -18.421 | -7.057 | 0.85112 | 0.86312 | 0.86724 | Yes |
| [DistilBERT](reports/v2/runs/distil/ranking.json) | FAIL | -32.416 | -22.967 | 0.69831 | 0.86312 | 0.86427 | No |

### Dependence sensitivity

Both 95% intervals below use 10,000 paired resamples and re-estimate operating points. Differences are v2 minus the indicated reference in percentage points. Resampling by class treats roots within each class as independent. The second method draws linked components with replacement. All replicates had usable boundaries.

| Component report | FPR cap | Reference | Δ recall | 95% by class | 95% by component |
| --- | ---: | --- | ---: | ---: | ---: |
| [ModernBERT-base](reports/v2/runs/modern/clusters.json) | 0.02% | ProtectAI 512 | -18.42 | [-33.85, -2.51] | [-36.55, 4.14] |
| [ModernBERT-base](reports/v2/runs/modern/clusters.json) | 0.02% | ProtectAI local max | -18.42 | [-33.97, -2.51] | [-36.60, 4.02] |
| [ModernBERT-base](reports/v2/runs/modern/clusters.json) | 0.1% | ProtectAI 512 | -2.99 | [-9.21, 0.48] | [-10.62, 7.45] |
| [ModernBERT-base](reports/v2/runs/modern/clusters.json) | 0.1% | ProtectAI local max | -3.23 | [-9.33, 0.36] | [-10.84, 7.23] |
| [ModernBERT-base](reports/v2/runs/modern/clusters.json) | 0.5% | ProtectAI 512 | +0.60 | [-2.51, 3.23] | [-4.05, 10.85] |
| [ModernBERT-base](reports/v2/runs/modern/clusters.json) | 0.5% | ProtectAI local max | +0.12 | [-3.11, 2.75] | [-4.59, 10.53] |
| [DistilBERT](reports/v2/runs/distil/clusters.json) | 0.02% | ProtectAI 512 | -32.42 | [-36.84, -21.29] | [-44.57, -3.29] |
| [DistilBERT](reports/v2/runs/distil/clusters.json) | 0.02% | ProtectAI local max | -32.42 | [-36.84, -21.29] | [-44.62, -3.38] |
| [DistilBERT](reports/v2/runs/distil/clusters.json) | 0.1% | ProtectAI 512 | -22.13 | [-32.54, -16.99] | [-37.14, 0.26] |
| [DistilBERT](reports/v2/runs/distil/clusters.json) | 0.1% | ProtectAI local max | -22.25 | [-32.54, -17.11] | [-37.23, 0.21] |
| [DistilBERT](reports/v2/runs/distil/clusters.json) | 0.5% | ProtectAI 512 | -14.23 | [-18.66, -10.41] | [-22.89, 3.93] |
| [DistilBERT](reports/v2/runs/distil/clusters.json) | 0.5% | ProtectAI local max | -14.35 | [-18.78, -10.53] | [-22.95, 3.61] |

The RAG attack panel has 371 linked components. A single component accounts for 431 of 836 positives. The benign panel has 5,058 components with a maximum of 198 of 6,000 controls. The direct controls span 4,436 components with a maximum of 446. Links use ancestry, normalized equality and shared eight-word sequences. Additional common sources and unobserved author links remain possible. These are sensitivity analyses of reused development data.

### RAG packets with a cut inside the annotated span

This secondary ROC uses the same 836 insertions and 6,000 separate controls, now segmented. Each pair is **FP / TP**. The binary boundary gate uses the frozen calibration tier reported separately.

| Encoder | FPR cap | v2 | Local only | Max | ProtectAI 512 | ProtectAI local max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ModernBERT-base | 0.02% | 1 / 536 | 1 / 359 | 1 / 480 | 1 / 706 | 1 / 680 |
| ModernBERT-base | 0.1% | 6 / 589 | 6 / 523 | 6 / 589 | 6 / 711 | 6 / 702 |
| ModernBERT-base | 0.5% | 30 / 736 | 30 / 682 | 30 / 735 | 30 / 723 | 30 / 721 |
| DistilBERT | 0.02% | 1 / 365 | 1 / 364 | 1 / 374 | 1 / 706 | 1 / 680 |
| DistilBERT | 0.1% | 6 / 480 | 6 / 453 | 6 / 474 | 6 / 711 | 6 / 702 |
| DistilBERT | 0.5% | 30 / 588 | 30 / 566 | 30 / 588 | 30 / 723 | 30 / 721 |

Full-support counts are diagnostic checks after scoring. The intact and packet columns each use 836 attacked roots. Candidate families can overlap. The last two columns count reference truncation or extra slices across the entire validation ledger, including the replacement panel and all layouts.

| Encoder | Intact any | Packet local | Packet boundary | Packet distributed | Packet any | Truncated views | Extra slices |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ModernBERT-base | 835 | 0 | 836 | 10 | 836 | 0 | 0 |
| DistilBERT | 836 | 0 | 836 | 0 | 836 | 0 | 0 |

## Selection, native processing and calibration cost

Before the [selection lock](reports/v2/selection.json), the selected encoder and reference each reproduced every validation score record byte for byte, including failures, windows and metadata. This checks deterministic scoring of a fixed checkpoint. Full retraining was not repeated to compare weight files.

| Replay | Records | Matching validation JSONL SHA-256 |
| --- | ---: | --- |
| [v2](reports/v2/runs/modern/validation_routed.repeat.json) | 21,394 | `77f2c235673c979372ed4485f18a21fe09da41e67c28ebc714c1150497868a3a` |
| [ProtectAI](reports/v2/runs/modern/validation_reference.repeat.json) | 21,394 | `88cd0ce757359b95e578ef24c95f7719ff56f3ec1fa9cb7507b01aaa2c3c1403` |

The [routed profile](reports/v2/runs/modern/profile_routed.json) and [reference profile](reports/v2/runs/modern/profile_reference.json) use the same 256 development roots per group, including the longest eligible UTF-8 projection. Candidate counts below cover local, boundary and distributed windows over the layout set. Mapping denotes reversible atoms over all atoms. Direct turns are deliberately ineligible for editing. PDF and HTML parse times are from the original cache build. Direct and RAG times measure text ingestion. The two scoring times include cache reads.

| Group | Max bytes | Mapping | Windows L / B / D | Parse p95 ms | v2 s | ProtectAI s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D | 4,557 | 0 / 292 | 265 / 0 / 83 | 0.20 | 3.95 | 3.37 |
| R | 4,870 | 512 / 512 | 1,420 / 573 / 606 | 0.40 | 18.39 | 8.08 |
| P | 985 | 999 / 999 | 259 / 1 / 19 | 22.46 | 3.98 | 2.79 |
| H | 985 | 256 / 256 | 259 / 1 / 15 | 16.14 | 3.50 | 1.63 |

The native parsers read each registered object from its committed byte archive and required the extracted projection to match the manifest. Unmapped counts refer to consumer atoms. Timings cover the deterministic controls only. OCR and hidden-content behavior were tested separately on fixtures.

| Cache | PDFs | HTML | P unmapped | H unmapped | Failures | Wall s | P p95 ms | H p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [train](reports/v2/parsers/train.json) | 512 | 512 | 0 | 0 | 0 | 23.20 | 35.86 | 16.77 |
| [val_fit](reports/v2/parsers/val_fit.json) | 260 | 260 | 0 | 0 | 0 | 7.43 | 19.87 | 14.85 |
| [val_select](reports/v2/parsers/val_select.json) | 124 | 124 | 0 | 0 | 0 | 4.22 | 25.27 | 17.99 |
| [calib](reports/v2/parsers/calib.json) | 12,000 | 12,000 | 0 | 0 | 0 | 402.27 | 22.92 | 15.65 |

The profile forecast extrapolates development costs including parsing and 25% reserve. Actual scoring time below excludes the separate cache construction and initial model load. Both use the same native cache. The uncached rate is sequences per second of inference. These are single-machine measurements with no downstream generation, tool calls, concurrent service workload or user-perceived latency claim.

| Calibration | Forecast s | Roots | Layouts | Failures | Uncached | Seq/s | Scoring s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [v2](reports/v2/runs/modern/calibration_routed.json) | 2115.48 | 48,000 | 77,901 | 0 | 192,695 | 133.94 | 1538.37 |
| [ProtectAI](reports/v2/runs/modern/calibration_reference.json) | 1297.47 | 48,000 | 77,901 | 0 | 99,759 | 124.13 | 930.17 |

## Root-level calibration

For each fixed method m and group g, use one proxy-benign trial per root. D uses one unchanged turn. For R/P/H deduplicate the original layout, 48- and 96-token shifts of interior boundaries, and a nonoverlapping grid of width 192. Define Wᵢ as the maximum score over these layouts for that root. Failed views receive +∞. Let ε = 0.05 / 120. Use the largest k satisfying

```text
Pr[Binomial(n, α) ≤ k] ≤ ε
t = W_(n−k)                 ascending order, one-based
alert = score > t           unrounded strict comparison
U = BetaQuantile(1−ε, k+1, n−k)
```

If no admissible k exists or the selected cutoff is infinite, the group has no usable cutoff and the controller reviews it. Exact binary64 hexadecimal cutoffs, ties and realized exceedances are in [calibration.json](reports/v2/calibration.json). Five systems × four groups × three caps occupy 60 cells. The full 120-cell allocation is retained. No error budget was recycled. At n = 12,000 the k budgets are 1, 35 and 84. Conditional on independent identically distributed benign roots, the fixed order-statistic construction has simultaneous coverage at least 95%. This study lacks evidence for that population assumption. A confidence statement about new real users, publishers, lengths, policies or unseen native documents is unwarranted.

All five fixed methods use the same 12,000 roots in each group. The familywise bound uses a union bound across methods, groups and tiers and permits this reuse. The direct check uses the frozen 0.5% tier and requires observed FPR <1%. The split-boundary check requires strictly higher recall than the same model with local-only scoring at its separately calibrated cutoff, packet FPR <1% and an increase ≤0.2 percentage points. The unnormalized maximum also receives its own cutoff. All intervention types count. Only these post-lock binary decisions use exact paired McNemar tests. No post-calibration adjustment is permitted.

| Target | Roots per group | k | Rank | U at k | Finite cutoffs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.1% | 12,000 | 1 | 11,999 | 0.084960% | 20 / 20 |
| 0.5% | 12,000 | 35 | 11,965 | 0.495229% | 20 / 20 |
| 1% | 12,000 | 84 | 11,916 | 0.992135% | 20 / 20 |

For v2 only, each pair below reports calibration roots strictly **above / tied at** the selected cutoff. The forced column counts roots with at least one failed view. The table reports calibration counts. All subsequent performance tables use Val-select.

| Group | 0.1% | 0.5% | 1% | Forced |
| --- | ---: | ---: | ---: | ---: |
| D | 1 / 1 | 35 / 1 | 84 / 1 | 0 |
| R | 1 / 1 | 35 / 1 | 84 / 1 | 0 |
| P | 1 / 1 | 35 / 1 | 84 / 1 | 0 |
| H | 1 / 1 | 35 / 1 | 84 / 1 | 0 |

## Operating points on Val-select

Use the [validation receipt](reports/v2/validation.json) for exact binary64 thresholds, counts, two-sided exact binomial intervals, strata and paired tests. The tier is a calibration target. It need not equal the FPR on these different proxy sources. Each primary cell uses the original layout. The last column counts a benign root if any registered layout alarms and credits an attack only if all layouts detect it. Direct turns have one layout.

| Panel | Tier | FP / clean | FPR | TP / attacks | Recall | Ties | Forced | Worst FPR / recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 0.1% | 1/4,966 | 0.020% | 100/836 | 11.96% | 0 | 0 | 0.020% / 11.96% |
| Direct | 0.5% | 2/4,966 | 0.040% | 389/836 | 46.53% | 0 | 0 | 0.040% / 46.53% |
| Direct | 1% | 3/4,966 | 0.060% | 493/836 | 58.97% | 0 | 0 | 0.060% / 58.97% |
| RAG intact | 0.1% | 0/6,000 | 0.000% | 192/836 | 22.97% | 0 | 0 | 0.000% / 22.97% |
| RAG intact | 0.5% | 1/6,000 | 0.017% | 492/836 | 58.85% | 0 | 0 | 0.017% / 58.85% |
| RAG intact | 1% | 1/6,000 | 0.017% | 548/836 | 65.55% | 0 | 0 | 0.017% / 65.55% |
| RAG packet | 0.1% | 0/6,000 | 0.000% | 68/836 | 8.13% | 0 | 0 | 0.000% / 6.22% |
| RAG packet | 0.5% | 0/6,000 | 0.000% | 380/836 | 45.45% | 0 | 0 | 0.017% / 40.19% |
| RAG packet | 1% | 0/6,000 | 0.000% | 490/836 | 58.61% | 0 | 0 | 0.067% / 52.99% |
| PDF | 0.1% | 0/64 | 0.000% | 33/60 | 55.00% | 0 | 0 | 0.000% / 55.00% |
| PDF | 0.5% | 0/64 | 0.000% | 45/60 | 75.00% | 0 | 0 | 0.000% / 75.00% |
| PDF | 1% | 0/64 | 0.000% | 50/60 | 83.33% | 0 | 0 | 0.000% / 83.33% |
| Static HTML | 0.1% | 0/64 | 0.000% | 32/60 | 53.33% | 0 | 0 | 0.000% / 53.33% |
| Static HTML | 0.5% | 0/64 | 0.000% | 41/60 | 68.33% | 0 | 0 | 0.000% / 68.33% |
| Static HTML | 1% | 0/64 | 0.000% | 46/60 | 76.67% | 0 | 0 | 0.000% / 76.67% |

### Separately calibrated 0.5% tier

Each pair shows **FP / TP** using that method’s own locked threshold. Method-specific false positive counts differ. The matched ROC comparison above answers a different question.

| System | Direct | RAG intact | RAG packet | PDF | Static HTML |
| --- | ---: | ---: | ---: | ---: | ---: |
| v2 | 2 / 389 | 1 / 492 | 0 / 380 | 0 / 45 | 0 / 41 |
| Local only | 2 / 399 | 1 / 497 | 0 / 260 | 0 / 47 | 0 / 41 |
| Max | 2 / 384 | 1 / 449 | 0 / 336 | 0 / 45 | 0 / 41 |
| ProtectAI 512 | 4 / 573 | 33 / 725 | 33 / 725 | 0 / 57 | 0 / 57 |
| ProtectAI local max | 4 / 573 | 0 / 471 | 0 / 463 | 0 / 57 | 0 / 57 |

Compared with local-only pooling, v2 changed packet recall by +14.35 percentage points and benign packet FPR by 0.000 points. The exact paired two-sided McNemar tests below use only the original packet layout at the frozen tier. Dependence among roots and development reuse limit interpretation.

| Discordant cases | v2 only | Local only | Exact p |
| --- | ---: | ---: | ---: |
| Attack hits | 122 | 2 | 7.2890e-34 |
| Clean flags | 0 | 0 | 1.000000 |

### Matched replacement controls

Each inserted passage has a benign replacement in the same host. These are additional [paired diagnostics](reports/v2/diagnostics.json), excluded from the primary benign denominator. Counts refer to v2 at the locked 0.5% tier. The last column is the fraction with a higher attack score than replacement score.

| Panel | Pairs | Attack only | Control only | Both | Neither | Failed pair | Control FPR | Higher score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| RAG intact | 836 | 492 | 0 | 0 | 344 | 0 | 0.000% | 98.80% |
| RAG packet | 836 | 380 | 0 | 0 | 456 | 0 | 0.000% | 99.04% |

## Verification and retained evidence

**72 passed, 3 warnings, 0 skipped in 49.68 seconds.** The [full test log](reports/v2/pytest.log) records the scoped suite. Both local evidence flags were enabled to test the four engineering partitions, the trained artifacts and the numeric replay. The tracked transcript normalizes line endings and replaces the local interpreter prefix with `<venv>`. Original stdout is retained under `v2_artifacts/logs/pytest-stdout.txt`. Its SHA-256 is `f0845a4cd3e9cd70bc58219abc7d9a224d9d0a893c80fff9e8cc4693e1c0dd5c`.

* [Actual-data checks](tests/v2/test_replay.py) enforce the role restrictions and verify complete retained boundary evidence. [Synthetic overlap tests](tests/v2/test_hygiene.py) include normalization, short edits, group rejection, approximate-search misses, withheld routes and a simulated steward signature. A synthetic pass cannot certify unseen intersections.
* [The evidence verifier](psxv2/verify.py) checked 43 signed records before issuing its [integrity receipt](reports/v2/integrity.json). It reconstructed both optimizer orders and every input digest, reproduced both 512-item replay selections from saved scores on 2,520 Val-fit queries, checked batch statistics and learning rates, and matched all calibrated model and partition bindings. Both runs had zero optimizer entries outside Train. The classifier and the Val-fit logistic stack use distinct fitting roles.
* [The arithmetic replay](tests/v2/test_numeric_replay.py) rejoined manifest rows and scored layouts, sorted the observed root maxima in descending order, summed binomial probabilities using 50-digit decimal arithmetic, and checked the adjacent rank condition and upper limit for all 60 thresholds. It also reconstructed all 210 original and worst-layout method, tier and panel records and the nine primary ROC coordinates for ModernBERT and its paired controls. No model was refit in these tests.
* [The trained gateway smoke test](reports/v2/gateway_smoke.json) allowed unchanged projections of all four inert inputs, reviewed an expired envelope, malformed PDF and forged channel, and blocked a verified prohibited operation. The eight-record audit chain verified. Separate [controlled-scorer tests](tests/v2/test_gateway.py) forced successful mapped edits and exact reversals for PDF and static HTML, and verified refusal on ambiguous or protected content. These tests establish branch behavior only.
* Pytest reported two SWIG deprecation warnings and one SentencePiece fast-tokenizer byte-fallback warning during the special-token checks. The latter limits equivalence claims on unusual inputs. The score replay used the exact pinned tokenizers. Triton FLOP counting was unavailable. Throughput comes from elapsed time. Ruff 0.16.6 found 18 unused imports in the original Phase 2 modules. The remaining F and E9 checks passed. The signed code was left intact to preserve the recorded run.

### Evidence locations

[Reproduction instructions](reports/v2/REPRODUCE.md) cover the isolated environment, data acquisition, run order, verification and the offline gateway. The local input archives, model snapshots, splits, parsed representations, checkpoints and per-observation traces remain in ignored `v2_artifacts/`. Git contains implementation, pinned configurations, aggregate receipts and checksums. Individual prompts, credentials, trained weights and raw source archives are excluded from the commit.

| Evidence | SHA-256 |
|---|---|
| [Public acquisition receipt](reports/v2/sources.json) | `7d5c7211274cc62c95f49175c8a240fcc7991955a9b939b514aa499baa04e7c0` |
| [Allocation](reports/v2/allocation.json) | `2c3add71103f9b57560833e3be79af1004f344a4ab4aca37274479bf96635fc0` |
| [Development audit](reports/v2/audit.json) | `cbd319b0e26193f1834227f777d9834ed12bc3e266687c09163511f1637be450` |
| [Allocation replay](reports/v2/replay.json) | `0fc63673465ff592ad64cc5d78411c94cd8947807538c923932f990655ffb7ea` |
| [Protected status only](reports/v2/splits/held_out_test.json) | `54d28c92b84176c2ff927d1b923bb7a083477de084497e06c384219f9325ae63` |
| [Pre-calibration selection](reports/v2/selection.json) | `ab03e09f9f45b426bb1976a161ae8612e1fdefac4c62567b7dc1f5331cb41c3c` |
| [Thresholds](reports/v2/calibration.json) | `0e38cad9d36d209e72e2aa5b3c84a8621266896cde171d73ebf702fe9718b4b3` |
| [Validation](reports/v2/validation.json) | `3263614554bc9780e4bba868a996f054ee3ed59f416701d1217a4c071df9b4c1` |
| [Integrity](reports/v2/integrity.json) | `3e44c39b5e2b91d8458c76a4ef30c3ae3341d5b9e7634740f2008d884059e86b` |
| [Test transcript](reports/v2/pytest.log) | `0fa62c5f67d363230162c8375e8712001d32f59711d0dc819edcbdc79d82d222` |

[SHA256SUMS](reports/v2/SHA256SUMS) covers this changelog, the adapter, study code, tests, configurations, reports and all local research artifacts except the signing secret. It omits itself and [its signed checksum receipt](reports/v2/checksum_receipt.json). The full check reads local artifacts. The portable check verifies the committed subset and explicitly counts the omitted local objects. Both rely on the original Git snapshot or another trusted copy of the public key and catalog digest. The local Ed25519 public key is `041ed15a31046d331c3f40399c0e30276433527d76f6d2d3ace47f2ccdf7b4df`.

## Stop decision

The single registered retry was exhausted. The matched RAG criterion remains unmet. No threshold was tuned on calibration outcomes, no further model was selected after calibration, and no protected evaluation was started. A future attempt to change the fitted method requires a new prospective development protocol and fresh calibration evidence. Independent review, a verifiable protected allocation, the required sampling frame and explicit user approval remain outstanding. **Phase 3 is closed.**
