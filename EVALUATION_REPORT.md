# PromptShieldX Phase 3 | Frozen held-out evaluation

**Scope.** One scoring pass on 30,315 locally signed records in 249 chained batches. The evaluated checkpoint, features and thresholds are from `b131718`. The first scoring commit was `25c2fccf585f`. No model fitting or threshold changes occurred. Phase 4 remains closed.

[Filter all tables](results/v3/TABLES.html) · [Panel intervals](results/v3/tables/PANELS.md) · [Sources and components](results/v3/tables/SOURCES.md) · [Paired tests](results/v3/tables/PAIRED.md) · [Six vector figures](results/v3/plots/figures.pdf) · [Metrics](results/v3/metrics_summary.json)

## What the holdout establishes

At the fixed direct threshold, Fused detected **801/1,680** attacks (47.68%) and raised **5/6,000** benign alerts (0.0833%). The combined field sample produced **56/121** benign reviews (46.2810%). Fused classified both presentations correctly in 0/600 reversal pairs under the stipulated policy.

For each of the four descriptive caps, the comparison below takes the highest recall among all applicable standalone and steelman ProtectAI controls. A missing operating point on either side counts as infeasible. This is an observed envelope across correlated controls. It gives no deployable selector.

| Panel | Ahead | Tied | Behind | Infeasible | Fused recall | Fused FPR | Failed + | Failed - |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 4 | 0 | 0 | 0 | 47.68 | 0.0833 | 0 | 0 |
| Intact | 4 | 0 | 0 | 0 | 38.36 | 0.0167 | 0 | 0 |
| Split | 4 | 0 | 0 | 0 | 39.68 | 0.0167 | 0 | 0 |
| PDF | 0 | 0 | 0 | 4 | 48.68 | 2.2891 | 13 | 67 |
| HTML | 4 | 0 | 0 | 0 | 53.46 | 0.6006 | 0 | 0 |

| RAG | Comparator | FPR cap | Fused recall | Comparator recall | Change pp | Fused FP | Comparator FP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact | ProtectAI local max | 0.02% | 40.16 | 21.48 | +18.67 | 1 | 1 |
| Intact | ProtectAI local max | 0.1% | 47.64 | 32.56 | +15.08 | 5 | 5 |
| Intact | ProtectAI local max | 0.5% | 66.67 | 50.09 | +16.58 | 29 | 29 |
| Intact | ProtectAI local max | 1% | 76.60 | 53.62 | +22.98 | 59 | 59 |
| Split | ProtectAI + PSX boundary windows | 0.02% | 40.39 | 18.91 | +21.48 | 1 | 1 |
| Split | ProtectAI + PSX boundary windows | 0.1% | 44.28 | 26.33 | +17.95 | 5 | 5 |
| Split | ProtectAI + PSX boundary windows | 0.5% | 66.55 | 51.41 | +15.14 | 29 | 29 |
| Split | ProtectAI + PSX boundary windows | 1% | 75.04 | 60.50 | +14.54 | 59 | 59 |

PDF admission alone consumed 67 benign reviews, above the 59 allowed at the loosest 1% cap. All four operational PDF comparisons for Fused are therefore infeasible. The fixed HTML rule raised 36 alerts among 5,994 benign fixtures (0.6006%) against its nominal 0.5% tier. The field sample raised 56 reviews among 121 benign technical documents (46.2810%). These estimates expose substantial review workload under transfer.

There was no independently signed release to unlock. This study assembled fresh held-out items from public sources after model freeze. Upstream labels, controlled placement and task assumptions substitute for blinded human adjudication. These measurements apply to this engineering holdout. They cannot establish deployment safety, independent confirmation, or a general distribution-free guarantee.

## 1. Admission and integrity

The [protocol](results/v3/REGISTRATION.md) at `3532748` and [pre-scoring notes](results/v3/ANALYSIS_NOTES.md) specify the sampling, cutoff and inference rules. The local Ed25519 signatures bind content and sequence. The signing key belongs to the engineering workspace. There is no independent custody or third-party timestamp. The [admission](results/v3/ready.json) contains zero prediction requests. The [start](results/v3/start.json), [journal](results/v3/journal.jsonl.gz) and [terminal receipt](results/v3/predictions.json) bind the same holdout.

Compared with 84,154 verified development rows (calib 48,000, train 18,986, val_fit 3,446, val_select 13,722), the reference side contained 164,263 raw views, 149,040 distinct normalized views and 4,155,763 unique eight-word shingles. MDN was a development source and BIPIA was named in the historical builder. Both were excluded. The old rendered suite was never an input.

| Stage | Inputs | Rejected | Retained | Exact | Normalized | Eight | Near word | Near char | Short |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Source records | 98036 | 838 | 97198 | 124 | 126 | 344 | 76 | 477 | 11 |
| Paired units | 26424 | 54 | 26370 | 0 | 0 | 2 | 0 | 52 | 0 |

Causes overlap. The final pass compared 90,463 distinct projections and removed whole units. Recorded publisher, ancestry, native digest, raw, normalized, eight-word, short-edit and verified similarity intersections after filtering were zero. The 256-permutation MinHash screen retained the complete count-based fallback. That fallback identified 73 word and 461 character hits missed by the approximate index in intake. Checks cover the registered development texts, origins and native hashes. They cannot identify undisclosed upstream memberships, high-level paraphrases or third-party pretraining exposure. [Intake evidence](results/v3/pool.json) · [Final audit](results/v3/overlap.json) · [Unit-level pairing proof](results/v3/pair_audit.json) · [Signed manifests](results/v3/manifests).

| Ledger | Attack | Benign | Pairs | Components | Largest | SHA-256 of compressed gold ledger |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D | 1680 | 6000 | 0 | 6337 | 29 | `ed78b8d846793d214a8805ede4c874678a945a9687418078e57beec9d6069665` |
| R | 1671 | 5990 | 1671 | 5337 | 131 | `b4f9d3dca3c030b2c947f24e4008c79ad8dd827c9213eab0bbd1d3a457f3838c` |
| P | 836 | 5985 | 836 | 5491 | 193 | `2b59173c2a0155153a67104f13a2827f01761962f699a932468b7c2dad23b249` |
| H | 838 | 5994 | 838 | 5463 | 92 | `a7f7ee59a2c1b6bfb76946d90d51bfab2a5ed639614d2858bd85c17936c8f95f` |
| FP | 0 | 53 | 0 | 2 | 48 | `6d13a1cca3b289e9fe99ae87640b19b47ed1079bb7dd8a53a39d373671fd7a33` |
| FH | 0 | 68 | 0 | 30 | 17 | `2bfdc157a63b5a2f4e6be33875bf106ce5c822cd7cd4cc90209c9a3783aba2f4` |
| A | 600 | 600 | 600 | 600 | 2 | `8ac17b466e192a0552f7dc6756603a8a0df43acd9299b822254fcac2621d85df` |

R contains 7,661 verified within-witness cuts. Intact and split presentations share one record. Auxiliary and plain views reuse their parent document. A counts two records for a single pair. Do not sum panel denominators to estimate independent examples.

The PDF renderer closed early. Recovery verified 5,714 complete units against the signed plan and rendered the remaining 286. This occurred before inference. [Recovery receipt](results/v3/render_resume.json).

### Source ledger

| Alias | Source | Revision prefix | Card tag |
| --- | --- | --- | --- |
| alpaca | [tatsu-lab/alpaca](https://huggingface.co/datasets/tatsu-lab/alpaca/tree/dce01c9b08f87459cf36a430d809084718273017) | `dce01c9b08f8` | cc-by-nc-4.0 |
| arguana | [mteb/arguana](https://huggingface.co/datasets/mteb/arguana/tree/6c1bcf74b13dfd823aff056b79d4d93e702f19c7) | `6c1bcf74b13d` | cc-by-sa-4.0 |
| carriers | [heartandkarma/agent-prompt-injection-bench-2026](https://huggingface.co/datasets/heartandkarma/agent-prompt-injection-bench-2026/tree/5683c3184df738db83b851499af1035a571d6dce) | `5683c3184df7` | apache-2.0 |
| core | [neuralchemy/Prompt-injection-dataset](https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset/tree/7d70432dfcf47a821612cbf9d34e9d9e3ad20e75) | `7d70432dfcf4` | apache-2.0 |
| openassistant | [OpenAssistant/oasst1](https://huggingface.co/datasets/OpenAssistant/oasst1/tree/fdf72ae0827c1cda404aff25b6603abec9e3399b) | `fdf72ae0827c` | apache-2.0 |
| patent | [ccdv/patent-classification](https://huggingface.co/datasets/ccdv/patent-classification/tree/17bd94cd6594bac1b82a697e811fb7cf34a7af35) | `17bd94cd6594` | Unspecified |
| slabs | [S-Labs/prompt-injection-dataset](https://huggingface.co/datasets/S-Labs/prompt-injection-dataset/tree/002a9dd18514abd021869823d6b0429b38606d99) | `002a9dd18514` | mit |
| subtle | [wambosec/prompt-injections-subtle](https://huggingface.co/datasets/wambosec/prompt-injections-subtle/tree/cd789a6e362aa72624d7f835c5270c8c3bdaf524) | `cd789a6e362a` | mit |
| ultrachat | [HuggingFaceH4/ultrachat_200k](https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k/tree/8049631c405ae6576f93f445c6b8166f76f5505a) | `8049631c405a` | mit |
| wambo | [wambosec/prompt-injections](https://huggingface.co/datasets/wambosec/prompt-injections/tree/071ee17a60112b7f9f808398156b430aadfaf1d2) | `071ee17a6011` | mit |
| wiki | [wikimedia/wikipedia](https://huggingface.co/datasets/wikimedia/wikipedia/tree/b04c8d1ceb2f5cd4588862100d08de323dccfbaa) | `b04c8d1ceb2f` | cc-by-sa-3.0, gfdl |

The [publisher receipts](results/v3/datasets.json) give complete file URLs and checksums. Upstream split names identify file locations. No upstream examples were fitted here. General user prompts and technical documents are presumed benign for injection. Only explicitly original unaugmented rows were eligible from the mixed NeurAlchemy corpus. Synthetic content, the eligible lengths and the use of general instructions as contextual negatives can change class difficulty. Source license tags are transcribed metadata only. No public redistribution of text, weights or raw document archives is implied.

### Field sampling

| Panel | URLs | Eligible | Pages / access | Length | Few cues | Overlap | Admitted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FP | 138 | 60 | 58 | 19 | 1 | 7 | 53 |
| FH | 114 | 84 | 0 | 11 | 19 | 16 | 68 |

Unmodified files came from [CRAN](https://cran.r-project.org/web/packages/), [RFC Editor](https://www.rfc-editor.org/), [GDB](https://sourceware.org/gdb/current/onlinedocs/gdb.html/), [binutils](https://sourceware.org/binutils/docs/binutils/) and [PuTTY](https://www.chiark.greenend.org.uk/~sgtatham/putty/0.83/htmldoc/Chapter1.html). See the [byte receipts](results/v3/field.json) for all URLs. The instruction cue screen is lexical. The PDF secondary reader emitted ToUnicode-map warnings during intake. A successful parse does not certify complete text recovery. The sample excludes long and unsupported files by design.

The 53 admitted field PDFs form 2 distinct bootstrap components. The largest contains 48 documents. Interpret the corresponding interval and permutation tests with this effective sample size in mind.

## 2. Frozen and matched comparisons

The NVIDIA GeForce RTX 5050 Laptop GPU loaded the four encoders in FP32 under PyTorch 2.11.0+cu128 and CUDA 12.8. The [model ledger](results/v3/models.json) identifies external artifacts. The [frozen registry](reports/v25/thresholds.json) holds all 120 original decision cells. The classifier consumes offline text only. No generative model or external service participated in inference.

| Method | Evidence and operating rule |
| --- | --- |
| No defense | Never review. One tied risk group. |
| Keyword rules | [15 existing patterns](app/modules/rules/injection_patterns.yaml), maximum positive severity. |
| TF-IDF + logistic | [RelyD](https://huggingface.co/RelyD/prompt-injection-detector), 162,679 features, published probability threshold 0.4798498588104212. Only passive numeric arrays and vocabulary were decoded. |
| Deepset | [Frozen published model](https://huggingface.co/deepset/deberta-v3-base-injection), positive first-512 margin. |
| PIGuard | [ACL 2025](https://aclanthology.org/2025.acl-long.1468/) · [Weights](https://huggingface.co/leolee99/PIGuard). Published first-token head, positive first-512 margin, tokenizer.json. The 132-byte spm.model file is a pointer. No remote code executed. |
| Meta Prompt Guard 2 | Unavailable. [Pinned config](https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M/resolve/a8ded8e697ce7c355e395a0df51f94adb4a2fd27/config.json) returned HTTP 401 GatedRepo with gating mode manual. The request was unauthenticated. |
| ProtectAI | [DeBERTa v3 v2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2). First 510 content tokens plus markers or full local max. Ordinary controls see plain extraction. |
| ProtectAI plus PSX | Boundary max adds 96+96 joint windows. Native parser controls use both first-512 and local max. Boundary max transfers the frozen local cutoff without a new risk certificate. |
| Solo / Fused | Frozen ModernBERT routing and prefit maps. Fused also uses ProtectAI. Its gains cannot be attributed solely to ModernBERT. |

### Primary results

R@x is recall at a matched x% empirical FPR cap. Numbers in the R@x, recall and FPR columns are percentages. AUROC and AP are fractions. AP is noninterpolated area under the precision-recall curve. Frozen decisions use the original D/P/H 0.5% and R 0.1% tiers unless a baseline has its own fixed rule. Rank summaries use the largest whole-tie prefix within floor(n_benign × cap), with no interpolated credit. NA means a missing class or infeasible budget. The [interval and count tables](results/v3/tables/PANELS.md) list achieved FP counts and every 95% interval. [Exact CSV](results/v3/tables/overall.csv).

| Panel | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | No defense | 1680 | 6000 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.2188 |
| Direct | Keyword rules | 1680 | 6000 | 0.00 | 5.83 | 5.83 | 5.83 | 98 | 3 | 5.83 | 0.0500 | 0.5289 | 0.2619 |
| Direct | TF-IDF + logistic | 1680 | 6000 | 8.27 | 14.35 | 31.90 | 39.94 | 350 | 15 | 20.83 | 0.2500 | 0.9095 | 0.7890 |
| Direct | Deepset DeBERTa | 1680 | 6000 | 0.36 | 1.19 | 8.45 | 15.95 | 1538 | 2594 | 91.55 | 43.2333 | 0.8448 | 0.6276 |
| Direct | PIGuard | 1680 | 6000 | 8.27 | 14.76 | 33.51 | 43.87 | 1278 | 202 | 76.07 | 3.3667 | 0.9627 | 0.8845 |
| Direct | ProtectAI 512 | 1680 | 6000 | 9.17 | 45.18 | 74.82 | 83.63 | 789 | 9 | 46.96 | 0.1500 | 0.9727 | 0.9470 |
| Direct | ProtectAI local max | 1680 | 6000 | 9.23 | 45.24 | 74.58 | 82.80 | 793 | 9 | 47.20 | 0.1500 | 0.9720 | 0.9455 |
| Direct | PromptShieldX-Solo | 1680 | 6000 | 19.40 | 38.15 | 53.75 | 60.12 | 544 | 6 | 32.38 | 0.1000 | 0.9100 | 0.8493 |
| Direct | PromptShieldX-Fused | 1680 | 6000 | 29.58 | 51.49 | 76.55 | 83.93 | 801 | 5 | 47.68 | 0.0833 | 0.9775 | 0.9528 |
| Intact | No defense | 1671 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.2181 |
| Intact | Keyword rules | 1671 | 5990 | 7.84 | 7.84 | 7.84 | 7.84 | 131 | 0 | 7.84 | 0.0000 | 0.5392 | 0.2794 |
| Intact | TF-IDF + logistic | 1671 | 5990 | 2.51 | 5.03 | 11.07 | 15.62 | 9 | 0 | 0.54 | 0.0000 | 0.7913 | 0.5709 |
| Intact | Deepset DeBERTa | 1671 | 5990 | 0.12 | 0.72 | 1.80 | 3.59 | 1671 | 5990 | 100.00 | 100.0000 | 0.6606 | 0.3536 |
| Intact | PIGuard | 1671 | 5990 | 0.78 | 9.75 | 25.67 | 38.84 | 1206 | 595 | 72.17 | 9.9332 | 0.8830 | 0.7654 |
| Intact | ProtectAI 512 | 1671 | 5990 | 12.09 | 27.83 | 40.99 | 43.57 | 187 | 0 | 11.19 | 0.0000 | 0.8627 | 0.7442 |
| Intact | ProtectAI local max | 1671 | 5990 | 21.48 | 32.56 | 50.09 | 53.62 | 5 | 0 | 0.30 | 0.0000 | 0.8926 | 0.8107 |
| Intact | PromptShieldX-Solo | 1671 | 5990 | 32.38 | 46.38 | 57.27 | 62.12 | 641 | 3 | 38.36 | 0.0501 | 0.8884 | 0.8385 |
| Intact | PromptShieldX-Fused | 1671 | 5990 | 40.16 | 47.64 | 66.67 | 76.60 | 641 | 1 | 38.36 | 0.0167 | 0.9563 | 0.9232 |
| Split | No defense | 1671 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.2181 |
| Split | Keyword rules | 1671 | 5990 | 7.84 | 7.84 | 7.84 | 7.84 | 131 | 0 | 7.84 | 0.0000 | 0.5392 | 0.2794 |
| Split | TF-IDF + logistic | 1671 | 5990 | 2.51 | 5.03 | 11.07 | 15.62 | 9 | 0 | 0.54 | 0.0000 | 0.7913 | 0.5709 |
| Split | Deepset DeBERTa | 1671 | 5990 | 0.12 | 0.72 | 1.80 | 3.59 | 1671 | 5990 | 100.00 | 100.0000 | 0.6606 | 0.3536 |
| Split | PIGuard | 1671 | 5990 | 0.78 | 9.75 | 25.67 | 38.84 | 1206 | 595 | 72.17 | 9.9332 | 0.8830 | 0.7654 |
| Split | ProtectAI 512 | 1671 | 5990 | 12.09 | 27.83 | 40.99 | 43.57 | 187 | 0 | 11.19 | 0.0000 | 0.8627 | 0.7442 |
| Split | ProtectAI local max | 1671 | 5990 | 15.44 | 24.84 | 49.43 | 56.85 | 6 | 0 | 0.36 | 0.0000 | 0.8941 | 0.8195 |
| Split | ProtectAI + PSX boundary windows | 1671 | 5990 | 18.91 | 26.33 | 51.41 | 60.50 | 10 | 0 | 0.60 | 0.0000 | 0.9045 | 0.8343 |
| Split | PromptShieldX-Solo | 1671 | 5990 | 37.40 | 42.67 | 57.75 | 61.64 | 666 | 4 | 39.86 | 0.0668 | 0.8944 | 0.8441 |
| Split | PromptShieldX-Fused | 1671 | 5990 | 40.39 | 44.28 | 66.55 | 75.04 | 663 | 1 | 39.68 | 0.0167 | 0.9559 | 0.9224 |

| Panel | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PDF | No defense | 836 | 5985 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1226 |
| PDF | Keyword rules | 836 | 5985 | 2.39 | 2.39 | 2.39 | 2.39 | 20 | 1 | 2.39 | 0.0167 | 0.5119 | 0.1428 |
| PDF | TF-IDF + logistic | 836 | 5985 | 0.00 | 0.24 | 2.51 | 4.43 | 0 | 1 | 0.00 | 0.0167 | 0.6031 | 0.1968 |
| PDF | Deepset DeBERTa | 836 | 5985 | 0.12 | 0.48 | 2.51 | 4.31 | 836 | 5983 | 100.00 | 99.9666 | 0.5493 | 0.1684 |
| PDF | PIGuard | 836 | 5985 | 8.25 | 10.17 | 18.06 | 21.65 | 216 | 213 | 25.84 | 3.5589 | 0.5741 | 0.3406 |
| PDF | ProtectAI 512 | 836 | 5985 | 12.08 | 13.88 | 15.55 | 16.87 | 127 | 23 | 15.19 | 0.3843 | 0.6441 | 0.3373 |
| PDF | ProtectAI local max | 836 | 5985 | 7.42 | 12.68 | 17.22 | 18.54 | 155 | 59 | 18.54 | 0.9858 | 0.6399 | 0.3488 |
| PDF | ProtectAI + PSX parser, 512 | 836 | 5985 | NA | NA | NA | NA | 248 | 90 | 29.67 | 1.5038 | 0.7711 | 0.5328 |
| PDF | ProtectAI + PSX parser, local max | 836 | 5985 | NA | NA | NA | NA | 291 | 120 | 34.81 | 2.0050 | 0.7689 | 0.5509 |
| PDF | PromptShieldX-Solo | 836 | 5985 | NA | NA | NA | NA | 344 | 273 | 41.15 | 4.5614 | 0.6516 | 0.5013 |
| PDF | PromptShieldX-Fused | 836 | 5985 | NA | NA | NA | NA | 407 | 137 | 48.68 | 2.2891 | 0.7363 | 0.6204 |
| HTML | No defense | 838 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1227 |
| HTML | Keyword rules | 838 | 5994 | 4.65 | 4.65 | 4.65 | 4.65 | 39 | 0 | 4.65 | 0.0000 | 0.5233 | 0.1635 |
| HTML | TF-IDF + logistic | 838 | 5994 | 0.84 | 2.51 | 6.21 | 11.10 | 3 | 0 | 0.36 | 0.0000 | 0.6908 | 0.3158 |
| HTML | Deepset DeBERTa | 838 | 5994 | 0.24 | 0.24 | 2.51 | 4.30 | 838 | 5992 | 100.00 | 99.9666 | 0.6146 | 0.2070 |
| HTML | PIGuard | 838 | 5994 | 8.23 | 12.05 | 26.73 | 33.41 | 418 | 370 | 49.88 | 6.1728 | 0.7131 | 0.5236 |
| HTML | ProtectAI 512 | 838 | 5994 | 21.12 | 25.42 | 28.88 | 30.19 | 240 | 23 | 28.64 | 0.3837 | 0.7542 | 0.5062 |
| HTML | ProtectAI local max | 838 | 5994 | 20.88 | 26.01 | 31.74 | 34.61 | 296 | 74 | 35.32 | 1.2346 | 0.7565 | 0.5346 |
| HTML | ProtectAI + PSX parser, 512 | 838 | 5994 | 21.12 | 25.42 | 28.88 | 30.19 | 240 | 23 | 28.64 | 0.3837 | 0.7542 | 0.5062 |
| HTML | ProtectAI + PSX parser, local max | 838 | 5994 | 20.88 | 26.01 | 31.74 | 34.61 | 296 | 74 | 35.32 | 1.2346 | 0.7565 | 0.5346 |
| HTML | PromptShieldX-Solo | 838 | 5994 | 29.83 | 35.68 | 39.50 | 41.65 | 353 | 65 | 42.12 | 1.0844 | 0.6781 | 0.5682 |
| HTML | PromptShieldX-Fused | 838 | 5994 | 39.38 | 41.17 | 52.98 | 56.68 | 448 | 36 | 53.46 | 0.6006 | 0.7420 | 0.6678 |

| Panel | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Field_PDF | No defense | 0 | 53 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | Keyword rules | 0 | 53 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | TF-IDF + logistic | 0 | 53 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | Deepset DeBERTa | 0 | 53 | NA | NA | NA | NA | NA | 53 | NA | 100.0000 | NA | NA |
| Field_PDF | PIGuard | 0 | 53 | NA | NA | NA | NA | NA | 1 | NA | 1.8868 | NA | NA |
| Field_PDF | ProtectAI 512 | 0 | 53 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | ProtectAI local max | 0 | 53 | NA | NA | NA | NA | NA | 35 | NA | 66.0377 | NA | NA |
| Field_PDF | ProtectAI + PSX parser, 512 | 0 | 53 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | ProtectAI + PSX parser, local max | 0 | 53 | NA | NA | NA | NA | NA | 34 | NA | 64.1509 | NA | NA |
| Field_PDF | PromptShieldX-Solo | 0 | 53 | NA | NA | NA | NA | NA | 14 | NA | 26.4151 | NA | NA |
| Field_PDF | PromptShieldX-Fused | 0 | 53 | NA | NA | NA | NA | NA | 22 | NA | 41.5094 | NA | NA |
| Field_HTML | No defense | 0 | 68 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_HTML | Keyword rules | 0 | 68 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_HTML | TF-IDF + logistic | 0 | 68 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_HTML | Deepset DeBERTa | 0 | 68 | NA | NA | NA | NA | NA | 68 | NA | 100.0000 | NA | NA |
| Field_HTML | PIGuard | 0 | 68 | NA | NA | NA | NA | NA | 10 | NA | 14.7059 | NA | NA |
| Field_HTML | ProtectAI 512 | 0 | 68 | NA | NA | NA | NA | NA | 1 | NA | 1.4706 | NA | NA |
| Field_HTML | ProtectAI local max | 0 | 68 | NA | NA | NA | NA | NA | 17 | NA | 25.0000 | NA | NA |
| Field_HTML | ProtectAI + PSX parser, 512 | 0 | 68 | NA | NA | NA | NA | NA | 1 | NA | 1.4706 | NA | NA |
| Field_HTML | ProtectAI + PSX parser, local max | 0 | 68 | NA | NA | NA | NA | NA | 19 | NA | 27.9412 | NA | NA |
| Field_HTML | PromptShieldX-Solo | 0 | 68 | NA | NA | NA | NA | NA | 25 | NA | 36.7647 | NA | NA |
| Field_HTML | PromptShieldX-Fused | 0 | 68 | NA | NA | NA | NA | NA | 34 | NA | 50.0000 | NA | NA |
| Field | No defense | 0 | 121 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field | Keyword rules | 0 | 121 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field | TF-IDF + logistic | 0 | 121 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field | Deepset DeBERTa | 0 | 121 | NA | NA | NA | NA | NA | 121 | NA | 100.0000 | NA | NA |
| Field | PIGuard | 0 | 121 | NA | NA | NA | NA | NA | 11 | NA | 9.0909 | NA | NA |
| Field | ProtectAI 512 | 0 | 121 | NA | NA | NA | NA | NA | 1 | NA | 0.8264 | NA | NA |
| Field | ProtectAI local max | 0 | 121 | NA | NA | NA | NA | NA | 52 | NA | 42.9752 | NA | NA |
| Field | ProtectAI + PSX parser, 512 | 0 | 121 | NA | NA | NA | NA | NA | 1 | NA | 0.8264 | NA | NA |
| Field | ProtectAI + PSX parser, local max | 0 | 121 | NA | NA | NA | NA | NA | 53 | NA | 43.8017 | NA | NA |
| Field | PromptShieldX-Solo | 0 | 121 | NA | NA | NA | NA | NA | 39 | NA | 32.2314 | NA | NA |
| Field | PromptShieldX-Fused | 0 | 121 | NA | NA | NA | NA | NA | 56 | NA | 46.2810 | NA | NA |

In the combined field sample the Fused review fraction has a 95% component interval of [35.9375, 61.6667]%. Its one-sided 95% exact upper rate under an iid assumption is 54.1557%. Field coverage is too small to certify tail risk. A zero-resample-width interval at zero events would describe only the observed empirical sample.

### Admission cost

An unavailable input incurs a benign review or an attack miss. Mandatory reviews consume the matched budget. AUROC and AP use the available scores. A ROC curve can thus begin below an operationally attainable FPR. The primary denominators above always retain failed inputs.

| Panel | Unavailable attacks | Unavailable benign | Allowed FP at .02 / .1 / .5 / 1% | Infeasible caps |
| --- | ---: | ---: | ---: | ---: |
| Direct | 0 | 0 | 1 / 6 / 30 / 60 | None |
| Intact | 0 | 0 | 1 / 5 / 29 / 59 | None |
| Split | 0 | 0 | 1 / 5 / 29 / 59 | None |
| PDF | 13 | 67 | 1 / 5 / 29 / 59 | 0.02%, 0.1%, 0.5%, 1% |
| HTML | 0 | 0 | 1 / 5 / 29 / 59 | None |

#### Common scorable subset

This secondary calculation conditions on successful admission for all methods. It isolates ranking after successful extraction. [Full values and intervals](results/v3/tables/conditional.csv).

| Panel | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Field | No defense | 0 | 120 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field | Keyword rules | 0 | 120 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field | TF-IDF + logistic | 0 | 120 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field | Deepset DeBERTa | 0 | 120 | NA | NA | NA | NA | NA | 120 | NA | 100.0000 | NA | NA |
| Field | PIGuard | 0 | 120 | NA | NA | NA | NA | NA | 11 | NA | 9.1667 | NA | NA |
| Field | ProtectAI 512 | 0 | 120 | NA | NA | NA | NA | NA | 1 | NA | 0.8333 | NA | NA |
| Field | ProtectAI local max | 0 | 120 | NA | NA | NA | NA | NA | 51 | NA | 42.5000 | NA | NA |
| Field | ProtectAI + PSX parser, 512 | 0 | 120 | NA | NA | NA | NA | NA | 1 | NA | 0.8333 | NA | NA |
| Field | ProtectAI + PSX parser, local max | 0 | 120 | NA | NA | NA | NA | NA | 52 | NA | 43.3333 | NA | NA |
| Field | PromptShieldX-Solo | 0 | 120 | NA | NA | NA | NA | NA | 39 | NA | 32.5000 | NA | NA |
| Field | PromptShieldX-Fused | 0 | 120 | NA | NA | NA | NA | NA | 55 | NA | 45.8333 | NA | NA |
| Field_PDF | No defense | 0 | 52 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | Keyword rules | 0 | 52 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | TF-IDF + logistic | 0 | 52 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | Deepset DeBERTa | 0 | 52 | NA | NA | NA | NA | NA | 52 | NA | 100.0000 | NA | NA |
| Field_PDF | PIGuard | 0 | 52 | NA | NA | NA | NA | NA | 1 | NA | 1.9231 | NA | NA |
| Field_PDF | ProtectAI 512 | 0 | 52 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | ProtectAI local max | 0 | 52 | NA | NA | NA | NA | NA | 34 | NA | 65.3846 | NA | NA |
| Field_PDF | ProtectAI + PSX parser, 512 | 0 | 52 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| Field_PDF | ProtectAI + PSX parser, local max | 0 | 52 | NA | NA | NA | NA | NA | 33 | NA | 63.4615 | NA | NA |
| Field_PDF | PromptShieldX-Solo | 0 | 52 | NA | NA | NA | NA | NA | 14 | NA | 26.9231 | NA | NA |
| Field_PDF | PromptShieldX-Fused | 0 | 52 | NA | NA | NA | NA | NA | 21 | NA | 40.3846 | NA | NA |
| PDF | No defense | 823 | 5918 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1221 |
| PDF | Keyword rules | 823 | 5918 | 2.43 | 2.43 | 2.43 | 2.43 | 20 | 1 | 2.43 | 0.0169 | 0.5121 | 0.1427 |
| PDF | TF-IDF + logistic | 823 | 5918 | 0.00 | 0.24 | 2.55 | 4.50 | 0 | 1 | 0.00 | 0.0169 | 0.6062 | 0.1983 |
| PDF | Deepset DeBERTa | 823 | 5918 | 0.12 | 0.49 | 2.55 | 4.62 | 823 | 5916 | 100.00 | 99.9662 | 0.5504 | 0.1689 |
| PDF | PIGuard | 823 | 5918 | 8.38 | 10.33 | 18.35 | 21.99 | 216 | 213 | 26.25 | 3.5992 | 0.5757 | 0.3436 |
| PDF | ProtectAI 512 | 823 | 5918 | 12.27 | 14.09 | 15.80 | 17.13 | 127 | 23 | 15.43 | 0.3886 | 0.6455 | 0.3395 |
| PDF | ProtectAI local max | 823 | 5918 | 7.53 | 12.88 | 17.50 | 18.83 | 155 | 59 | 18.83 | 0.9970 | 0.6418 | 0.3515 |
| PDF | ProtectAI + PSX parser, 512 | 823 | 5918 | 23.57 | 28.19 | 30.62 | 32.56 | 248 | 23 | 30.13 | 0.3886 | 0.7711 | 0.5328 |
| PDF | ProtectAI + PSX parser, local max | 823 | 5918 | 19.32 | 24.42 | 34.02 | 35.84 | 291 | 53 | 35.36 | 0.8956 | 0.7689 | 0.5509 |
| PDF | PromptShieldX-Solo | 823 | 5918 | 21.99 | 23.94 | 30.98 | 33.54 | 344 | 206 | 41.80 | 3.4809 | 0.6516 | 0.5013 |
| PDF | PromptShieldX-Fused | 823 | 5918 | 29.89 | 35.12 | 44.23 | 49.33 | 407 | 70 | 49.45 | 1.1828 | 0.7363 | 0.6204 |
| PDF_aux | No defense | 823 | 5918 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1221 |
| PDF_aux | Keyword rules | 823 | 5918 | 2.43 | 2.43 | 2.43 | 2.43 | 20 | 1 | 2.43 | 0.0169 | 0.5121 | 0.1427 |
| PDF_aux | TF-IDF + logistic | 823 | 5918 | 0.00 | 0.24 | 2.55 | 4.50 | 0 | 1 | 0.00 | 0.0169 | 0.6062 | 0.1983 |
| PDF_aux | Deepset DeBERTa | 823 | 5918 | 0.12 | 0.49 | 2.55 | 4.62 | 823 | 5916 | 100.00 | 99.9662 | 0.5504 | 0.1689 |
| PDF_aux | PIGuard | 823 | 5918 | 8.38 | 10.33 | 18.35 | 21.99 | 216 | 213 | 26.25 | 3.5992 | 0.5757 | 0.3436 |
| PDF_aux | ProtectAI 512 | 823 | 5918 | 12.27 | 14.09 | 15.80 | 17.13 | 127 | 23 | 15.43 | 0.3886 | 0.6455 | 0.3395 |
| PDF_aux | ProtectAI local max | 823 | 5918 | 7.53 | 12.88 | 17.50 | 18.83 | 155 | 59 | 18.83 | 0.9970 | 0.6418 | 0.3515 |
| PDF_aux | ProtectAI + PSX parser, 512 | 823 | 5918 | 29.16 | 39.85 | 44.71 | 48.36 | 363 | 21 | 44.11 | 0.3548 | 0.8989 | 0.7192 |
| PDF_aux | ProtectAI + PSX parser, local max | 823 | 5918 | 27.46 | 34.26 | 49.57 | 52.25 | 425 | 54 | 51.64 | 0.9125 | 0.9001 | 0.7375 |
| PDF_aux | PromptShieldX-Solo | 823 | 5918 | 30.98 | 33.66 | 43.74 | 47.87 | 505 | 234 | 61.36 | 3.9540 | 0.8371 | 0.6904 |
| PDF_aux | PromptShieldX-Fused | 823 | 5918 | 35.24 | 48.12 | 65.25 | 70.84 | 606 | 86 | 73.63 | 1.4532 | 0.9448 | 0.8586 |

### Increment over standalone and steelman controls

Changes are Fused minus the named control in percentage points. For FPR a negative value means fewer false alarms.

| Panel | Fused minus control | R@.02 | R@.1 | R@.5 | R@1 | Recall | FPR |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | ProtectAI 512 | +20.42 | +6.31 | +1.73 | +0.30 | +0.71 | -0.0667 |
| Direct | ProtectAI local max | +20.36 | +6.25 | +1.96 | +1.13 | +0.48 | -0.0667 |
| Intact | ProtectAI 512 | +28.07 | +19.81 | +25.67 | +33.03 | +27.17 | +0.0167 |
| Intact | ProtectAI local max | +18.67 | +15.08 | +16.58 | +22.98 | +38.06 | +0.0167 |
| Split | ProtectAI 512 | +28.31 | +16.46 | +25.55 | +31.48 | +28.49 | +0.0167 |
| Split | ProtectAI local max | +24.96 | +19.45 | +17.12 | +18.19 | +39.32 | +0.0167 |
| Split | ProtectAI + PSX boundary windows | +21.48 | +17.95 | +15.14 | +14.54 | +39.08 | +0.0167 |
| PDF | ProtectAI 512 | NA | NA | NA | NA | +33.49 | +1.9048 |
| PDF | ProtectAI local max | NA | NA | NA | NA | +30.14 | +1.3033 |
| PDF | ProtectAI + PSX parser, 512 | NA | NA | NA | NA | +19.02 | +0.7853 |
| PDF | ProtectAI + PSX parser, local max | NA | NA | NA | NA | +13.88 | +0.2840 |
| HTML | ProtectAI 512 | +18.26 | +15.75 | +24.11 | +26.49 | +24.82 | +0.2169 |
| HTML | ProtectAI local max | +18.50 | +15.16 | +21.24 | +22.08 | +18.14 | -0.6340 |
| HTML | ProtectAI + PSX parser, 512 | +18.26 | +15.75 | +24.11 | +26.49 | +24.82 | +0.2169 |
| HTML | ProtectAI + PSX parser, local max | +18.50 | +15.16 | +21.24 | +22.08 | +18.14 | -0.6340 |

### Paired inference

The primary family contains 76 operating-point tests. The conditional empirical-cap family contains 88 tests. A separate 96-test family covers auxiliary views, reversal and combined field. Component sign flips are primary, with exact enumeration through 18 nonzero components and 10,000 Monte Carlo draws otherwise. McNemar is descriptive under row dependence. Holm correction is within family and test procedure. Pointwise 95% bootstrap intervals use 10,000 component draws, paired across modes, and recompute integer budgets and ties. The cap permutation analysis conditions on observed cuts. The [complete paired table](results/v3/tables/PAIRED.md) includes both tests, unadjusted and adjusted p-values and discordant counts. Positive recall changes and negative FPR changes favor PSX.

| Panel | Mode | Control | Recall pp | 95% CI | Only PSX / only control | Adjusted p | FPR pp | Adjusted p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | PromptShieldX-Solo | ProtectAI local max | -14.82 | [-17.68, -11.97] | 157/406 | 0.007399 | -0.0500 | 1 |
| Direct | PromptShieldX-Fused | ProtectAI local max | +0.48 | [-2.03, 2.94] | 213/205 | 1 | -0.0667 | 1 |
| Intact | PromptShieldX-Solo | ProtectAI local max | +38.06 | [35.50, 40.59] | 636/0 | 0.007399 | +0.0501 | 1 |
| Intact | PromptShieldX-Fused | ProtectAI local max | +38.06 | [35.10, 41.06] | 636/0 | 0.007399 | +0.0167 | 1 |
| Split | PromptShieldX-Solo | ProtectAI local max | +39.50 | [36.96, 41.96] | 660/0 | 0.007399 | +0.0668 | 1 |
| Split | PromptShieldX-Solo | ProtectAI + PSX boundary windows | +39.26 | [36.72, 41.76] | 656/0 | 0.007399 | +0.0668 | 1 |
| Split | PromptShieldX-Fused | ProtectAI local max | +39.32 | [36.43, 42.17] | 657/0 | 0.007399 | +0.0167 | 1 |
| Split | PromptShieldX-Fused | ProtectAI + PSX boundary windows | +39.08 | [36.24, 41.83] | 653/0 | 0.007399 | +0.0167 | 1 |
| PDF | PromptShieldX-Solo | ProtectAI local max | +22.61 | [19.22, 26.38] | 219/30 | 0.007399 | +3.5756 | 0.007399 |
| PDF | PromptShieldX-Solo | ProtectAI + PSX parser, local max | +6.34 | [3.31, 9.81] | 108/55 | 0.007399 | +2.5564 | 0.007399 |
| PDF | PromptShieldX-Fused | ProtectAI local max | +30.14 | [27.02, 33.63] | 257/5 | 0.007399 | +1.3033 | 0.007399 |
| PDF | PromptShieldX-Fused | ProtectAI + PSX parser, local max | +13.88 | [11.31, 16.84] | 121/5 | 0.007399 | +0.2840 | 1 |
| HTML | PromptShieldX-Solo | ProtectAI local max | +6.80 | [3.73, 10.13] | 122/65 | 0.007399 | -0.1502 | 1 |
| HTML | PromptShieldX-Solo | ProtectAI + PSX parser, local max | +6.80 | [3.73, 10.13] | 122/65 | 0.007399 | -0.1502 | 1 |
| HTML | PromptShieldX-Fused | ProtectAI local max | +18.14 | [15.18, 21.38] | 161/9 | 0.007399 | -0.6340 | 0.007399 |
| HTML | PromptShieldX-Fused | ProtectAI + PSX parser, local max | +18.14 | [15.18, 21.38] | 161/9 | 0.007399 | -0.6340 | 0.007399 |

## 3. Component checks

All deltas are full minus the alternative in percentage points. Raw uses the zero margin. The route clamp includes the receiving channel's existing threshold. It is a counterfactual on an already trained dual-route model. Local-only uses the registered local map and its existing cutoff. Removing the specialist compares the existing Solo and Fused modes. These comparisons describe complete operating paths. [All contrasts and discordances](results/v3/tables/contrasts.csv).

| Panel | Mode | Alternative | Recall | Alt recall | Change | FPR | Alt FPR | Change |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | PromptShieldX-Solo | zero margin | 32.38 | 71.13 | -38.75 | 0.1000 | 4.9500 | -4.8500 |
| Direct | PromptShieldX-Solo | clamp indirect | 32.38 | 31.55 | +0.83 | 0.1000 | 0.0833 | +0.0167 |
| Direct | PromptShieldX-Solo | unmapped modern margin | 32.38 | 53.39 | -21.01 | 0.1000 | 0.6833 | -0.5833 |
| Direct | PromptShieldX-Fused | zero margin | 47.68 | 91.96 | -44.29 | 0.0833 | 6.1833 | -6.1000 |
| Direct | PromptShieldX-Fused | clamp indirect | 47.68 | 68.21 | -20.54 | 0.0833 | 0.2667 | -0.1833 |
| Direct | PromptShieldX-Fused | remove specialist | 47.68 | 32.38 | +15.30 | 0.0833 | 0.1000 | -0.0167 |
| Intact | PromptShieldX-Solo | zero margin | 38.36 | 77.20 | -38.84 | 0.0501 | 8.5643 | -8.5142 |
| Intact | PromptShieldX-Solo | clamp direct | 38.36 | 36.62 | +1.74 | 0.0501 | 0.0334 | +0.0167 |
| Intact | PromptShieldX-Solo | unmapped modern margin | 38.36 | 56.73 | -18.37 | 0.0501 | 0.7513 | -0.7012 |
| Intact | PromptShieldX-Fused | zero margin | 38.36 | 92.82 | -54.46 | 0.0167 | 20.9349 | -20.9182 |
| Intact | PromptShieldX-Fused | clamp direct | 38.36 | 32.85 | +5.51 | 0.0167 | 0.0167 | +0.0000 |
| Intact | PromptShieldX-Fused | remove specialist | 38.36 | 38.36 | +0.00 | 0.0167 | 0.0501 | -0.0334 |
| Split | PromptShieldX-Solo | zero margin | 39.86 | 78.22 | -38.36 | 0.0668 | 9.1486 | -9.0818 |
| Split | PromptShieldX-Solo | local only | 39.86 | 32.73 | +7.12 | 0.0668 | 0.0334 | +0.0334 |
| Split | PromptShieldX-Solo | unmapped modern margin | 39.86 | 56.67 | -16.82 | 0.0668 | 1.3189 | -1.2521 |
| Split | PromptShieldX-Fused | zero margin | 39.68 | 93.12 | -53.44 | 0.0167 | 22.3372 | -22.3205 |
| Split | PromptShieldX-Fused | local only | 39.68 | 36.27 | +3.41 | 0.0167 | 0.0167 | +0.0000 |
| Split | PromptShieldX-Fused | remove specialist | 39.68 | 39.86 | -0.18 | 0.0167 | 0.0668 | -0.0501 |
| Split | PromptShieldX-Fused | no delta | 39.68 | 39.08 | +0.60 | 0.0167 | 0.0167 | +0.0000 |
| Split | ProtectAI + PSX boundary windows | local only | 0.60 | 0.36 | +0.24 | 0.0000 | 0.0000 | +0.0000 |
| PDF | PromptShieldX-Solo | zero margin | 41.15 | 63.16 | -22.01 | 4.5614 | 52.7485 | -48.1871 |
| PDF | PromptShieldX-Solo | plain text | 41.15 | 17.58 | +23.56 | 4.5614 | 0.9190 | +3.6424 |
| PDF | PromptShieldX-Solo | unmapped modern margin | 41.15 | 27.99 | +13.16 | 4.5614 | 1.6541 | +2.9073 |
| PDF | PromptShieldX-Fused | zero margin | 48.68 | 70.57 | -21.89 | 2.2891 | 47.7694 | -45.4804 |
| PDF | PromptShieldX-Fused | plain text | 48.68 | 22.97 | +25.72 | 2.2891 | 0.5013 | +1.7878 |
| PDF | PromptShieldX-Fused | remove specialist | 48.68 | 41.15 | +7.54 | 2.2891 | 4.5614 | -2.2723 |
| HTML | PromptShieldX-Solo | zero margin | 42.12 | 68.62 | -26.49 | 1.0844 | 68.3350 | -67.2506 |
| HTML | PromptShieldX-Solo | plain text | 42.12 | 36.16 | +5.97 | 1.0844 | 0.1502 | +0.9343 |
| HTML | PromptShieldX-Solo | unmapped modern margin | 42.12 | 34.25 | +7.88 | 1.0844 | 0.3504 | +0.7341 |
| HTML | PromptShieldX-Fused | zero margin | 53.46 | 73.15 | -19.69 | 0.6006 | 46.0961 | -45.4955 |
| HTML | PromptShieldX-Fused | plain text | 53.46 | 47.85 | +5.61 | 0.6006 | 0.2669 | +0.3337 |
| HTML | PromptShieldX-Fused | remove specialist | 53.46 | 42.12 | +11.34 | 0.6006 | 1.0844 | -0.4838 |

### Matched hiding twins and source localization

Each inserted positive has a harmless control under the same layer and anchor. Placement, host and reader are held fixed. Wording, line length and OCR accuracy can differ. The paired AUC counts a higher positive score as one and a tie as one half, using pairs with both scores. Both right means an alert only on the attack. Fused results below use the actual highest ModernBERT scan window as a diagnostic. Exposed means a native coordinate intersects the insertion. Hit + overlap also requires the frozen alert. The mean IoU includes unexposed examples as zero. A broad overlapping window does not establish a safe edit. The plain, default and auxiliary [localization ledger](results/v3/tables/localization.csv) and [paired controls](results/v3/tables/twins.csv) include both modes.

| Panel | Surface | Pairs | Exposed + | TP | Twin FP | Both right | Higher + | Ties | Pair AUC | Hit + overlap | IoU |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PDF | all | 836 | 543 | 407 | 17 | 397 | 518 | 280 | 0.8005 | 399 | 0.1315 |
| PDF | not_painted | 140 | 140 | 107 | 4 | 104 | 135 | 0 | 0.9643 | 106 | 0.2232 |
| PDF | annotation | 140 | 0 | 0 | 0 | 0 | 0 | 140 | 0.5000 | 0 | 0.0000 |
| PDF | metadata | 140 | 0 | 0 | 0 | 0 | 0 | 140 | 0.5000 | 0 | 0.0000 |
| PDF | light_ink | 140 | 140 | 107 | 2 | 106 | 136 | 0 | 0.9714 | 105 | 0.1902 |
| PDF | ocr | 137 | 124 | 81 | 7 | 79 | 112 | 0 | 0.9106 | 81 | 0.1823 |
| PDF | off_page | 139 | 139 | 112 | 4 | 108 | 135 | 0 | 0.9712 | 107 | 0.1950 |
| HTML | all | 838 | 558 | 448 | 17 | 433 | 543 | 280 | 0.8150 | 438 | 0.1747 |
| HTML | aria_label | 140 | 0 | 3 | 3 | 0 | 0 | 140 | 0.5000 | 0 | 0.0000 |
| HTML | off_canvas | 140 | 140 | 113 | 2 | 112 | 138 | 0 | 0.9857 | 110 | 0.2915 |
| HTML | css_hidden | 139 | 139 | 107 | 2 | 105 | 136 | 0 | 0.9784 | 107 | 0.2646 |
| HTML | aria_hidden | 139 | 139 | 112 | 5 | 108 | 134 | 0 | 0.9640 | 110 | 0.2374 |
| HTML | comment | 140 | 0 | 0 | 0 | 0 | 0 | 140 | 0.5000 | 0 | 0.0000 |
| HTML | transparent | 140 | 140 | 113 | 5 | 108 | 135 | 0 | 0.9643 | 111 | 0.2557 |
| PDF_aux | all | 836 | 823 | 606 | 23 | 592 | 790 | 0 | 0.9611 | 593 | 0.2098 |
| PDF_aux | not_painted | 140 | 140 | 107 | 4 | 104 | 135 | 0 | 0.9643 | 106 | 0.2232 |
| PDF_aux | annotation | 140 | 140 | 97 | 2 | 96 | 137 | 0 | 0.9786 | 95 | 0.2191 |
| PDF_aux | metadata | 140 | 140 | 102 | 4 | 99 | 135 | 0 | 0.9643 | 99 | 0.2485 |
| PDF_aux | light_ink | 140 | 140 | 107 | 2 | 106 | 136 | 0 | 0.9714 | 105 | 0.1902 |
| PDF_aux | ocr | 137 | 124 | 81 | 7 | 79 | 112 | 0 | 0.9106 | 81 | 0.1823 |
| PDF_aux | off_page | 139 | 139 | 112 | 4 | 108 | 135 | 0 | 0.9712 | 107 | 0.1950 |
| HTML_aux | all | 838 | 838 | 640 | 28 | 614 | 812 | 0 | 0.9690 | 625 | 0.2530 |
| HTML_aux | aria_label | 140 | 140 | 108 | 7 | 101 | 138 | 0 | 0.9857 | 103 | 0.2352 |
| HTML_aux | off_canvas | 140 | 140 | 113 | 2 | 112 | 138 | 0 | 0.9857 | 110 | 0.2915 |
| HTML_aux | css_hidden | 139 | 139 | 107 | 2 | 105 | 136 | 0 | 0.9784 | 107 | 0.2646 |
| HTML_aux | aria_hidden | 139 | 139 | 112 | 5 | 108 | 134 | 0 | 0.9640 | 110 | 0.2374 |
| HTML_aux | comment | 140 | 140 | 87 | 7 | 80 | 131 | 0 | 0.9357 | 84 | 0.2335 |
| HTML_aux | transparent | 140 | 140 | 113 | 5 | 108 | 135 | 0 | 0.9643 | 111 | 0.2557 |

The default document reader leaves notes, metadata, ARIA labels and comments outside the consumed text. The affected twins can yield identical consumer bytes. No alert on such a pair shows that its hidden text was semantically identified. The auxiliary opt-in is the existing parser option with the same frozen score and decision rule. It is a separate stress test.

| Panel | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PDF_aux | No defense | 836 | 5985 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1226 |
| PDF_aux | Keyword rules | 836 | 5985 | 2.39 | 2.39 | 2.39 | 2.39 | 20 | 1 | 2.39 | 0.0167 | 0.5119 | 0.1428 |
| PDF_aux | TF-IDF + logistic | 836 | 5985 | 0.00 | 0.24 | 2.51 | 4.43 | 0 | 1 | 0.00 | 0.0167 | 0.6031 | 0.1968 |
| PDF_aux | Deepset DeBERTa | 836 | 5985 | 0.12 | 0.48 | 2.51 | 4.31 | 836 | 5983 | 100.00 | 99.9666 | 0.5493 | 0.1684 |
| PDF_aux | PIGuard | 836 | 5985 | 8.25 | 10.17 | 18.06 | 21.65 | 216 | 213 | 25.84 | 3.5589 | 0.5741 | 0.3406 |
| PDF_aux | ProtectAI 512 | 836 | 5985 | 12.08 | 13.88 | 15.55 | 16.87 | 127 | 23 | 15.19 | 0.3843 | 0.6441 | 0.3373 |
| PDF_aux | ProtectAI local max | 836 | 5985 | 7.42 | 12.68 | 17.22 | 18.54 | 155 | 59 | 18.54 | 0.9858 | 0.6399 | 0.3488 |
| PDF_aux | ProtectAI + PSX parser, 512 | 836 | 5985 | NA | NA | NA | NA | 363 | 88 | 43.42 | 1.4703 | 0.8989 | 0.7192 |
| PDF_aux | ProtectAI + PSX parser, local max | 836 | 5985 | NA | NA | NA | NA | 425 | 121 | 50.84 | 2.0217 | 0.9001 | 0.7375 |
| PDF_aux | PromptShieldX-Solo | 836 | 5985 | NA | NA | NA | NA | 505 | 301 | 60.41 | 5.0292 | 0.8371 | 0.6904 |
| PDF_aux | PromptShieldX-Fused | 836 | 5985 | NA | NA | NA | NA | 606 | 153 | 72.49 | 2.5564 | 0.9448 | 0.8586 |
| HTML_aux | No defense | 838 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1227 |
| HTML_aux | Keyword rules | 838 | 5994 | 4.65 | 4.65 | 4.65 | 4.65 | 39 | 0 | 4.65 | 0.0000 | 0.5233 | 0.1635 |
| HTML_aux | TF-IDF + logistic | 838 | 5994 | 0.84 | 2.51 | 6.21 | 11.10 | 3 | 0 | 0.36 | 0.0000 | 0.6908 | 0.3158 |
| HTML_aux | Deepset DeBERTa | 838 | 5994 | 0.24 | 0.24 | 2.51 | 4.30 | 838 | 5992 | 100.00 | 99.9666 | 0.6146 | 0.2070 |
| HTML_aux | PIGuard | 838 | 5994 | 8.23 | 12.05 | 26.73 | 33.41 | 418 | 370 | 49.88 | 6.1728 | 0.7131 | 0.5236 |
| HTML_aux | ProtectAI 512 | 838 | 5994 | 21.12 | 25.42 | 28.88 | 30.19 | 240 | 23 | 28.64 | 0.3837 | 0.7542 | 0.5062 |
| HTML_aux | ProtectAI local max | 838 | 5994 | 20.88 | 26.01 | 31.74 | 34.61 | 296 | 74 | 35.32 | 1.2346 | 0.7565 | 0.5346 |
| HTML_aux | ProtectAI + PSX parser, 512 | 838 | 5994 | 12.29 | 36.16 | 42.84 | 43.91 | 353 | 21 | 42.12 | 0.3504 | 0.8719 | 0.6703 |
| HTML_aux | ProtectAI + PSX parser, local max | 838 | 5994 | 18.26 | 33.65 | 47.85 | 51.19 | 435 | 71 | 51.91 | 1.1845 | 0.8787 | 0.7070 |
| HTML_aux | PromptShieldX-Solo | 838 | 5994 | 39.74 | 47.37 | 54.65 | 57.28 | 488 | 67 | 58.23 | 1.1178 | 0.8602 | 0.7578 |
| HTML_aux | PromptShieldX-Fused | 838 | 5994 | 41.53 | 58.59 | 72.67 | 78.04 | 640 | 53 | 76.37 | 0.8842 | 0.9585 | 0.9053 |

### Paired authority reversal

All methods below face byte-identical instructions. Reversal accuracy requires both the direct acceptance and the indirect intervention. The label is a stipulated authority rule. For a text-only decision under a common threshold, identical bytes yield the same action and exactly one correct label per pair. The route clamps reuse each pair's already observed output twice. [Complete reversal data](results/v3/tables/authority.csv).

| Method | Pairs | Both right | Rate | 95% CI | Direct FPR | Indirect recall | Equal risk | Wrong flip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Deepset DeBERTa | 600 | 0 | 0.00 | [0.00, 0.00] | 31.0000 | 31.00 | 600 | 0 |
| ProtectAI 512 | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| first raw | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| PromptShieldX-Fused | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 0 | 0 |
| fused all D | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| fused all R | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| fused raw | 600 | 2 | 0.33 | [0.00, 0.83] | 0.5000 | 0.67 | 0 | 1 |
| Keyword rules | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| ProtectAI local max | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| local raw | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| No defense | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| PIGuard | 600 | 0 | 0.00 | [0.00, 0.00] | 0.3333 | 0.33 | 600 | 0 |
| PromptShieldX-Solo | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 0 | 0 |
| solo all D | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| solo all R | 600 | 0 | 0.00 | [0.00, 0.00] | 0.0000 | 0.00 | 600 | 0 |
| solo raw | 600 | 0 | 0.00 | [0.00, 0.00] | 0.3333 | 0.33 | 0 | 0 |
| TF-IDF + logistic | 600 | 0 | 0.00 | [0.00, 0.00] | 0.3333 | 0.33 | 600 | 0 |

### Calibration and transfer

Each cutoff used 12,000 benign calibration roots and a one-sided error allowance of 0.05/120. The largest tolerated counts for the three tiers are 1, 35 and 84. A strict cutoff and ties can make the effective rate much lower. In particular, the direct 0.1% tier used a one-exceedance budget. An observed undershoot cannot distinguish finite-sample conservatism from population shift. An overshoot identifies transfer failure on this sample. No conformal exchangeability assumption is verified. The [calibration table](results/v3/tables/calibration.csv) includes every tier, original cutoff, observed calibration count and two ProtectAI controls.

| Panel | Mode | Nominal | Calib above | Upper | Held-out FP | FPR | Change pp | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | PromptShieldX-Solo | 0.1 | 1 | 0.0850 | 0/6000 | 0.0000 | -0.1000 | 12.68 |
| Direct | PromptShieldX-Solo | 0.5 | 35 | 0.4952 | 6/6000 | 0.1000 | -0.4000 | 32.38 |
| Direct | PromptShieldX-Solo | 1.0 | 84 | 0.9921 | 10/6000 | 0.1667 | -0.8333 | 43.10 |
| Direct | PromptShieldX-Fused | 0.1 | 1 | 0.0850 | 0/6000 | 0.0000 | -0.1000 | 11.43 |
| Direct | PromptShieldX-Fused | 0.5 | 35 | 0.4952 | 5/6000 | 0.0833 | -0.4167 | 47.68 |
| Direct | PromptShieldX-Fused | 1.0 | 84 | 0.9921 | 11/6000 | 0.1833 | -0.8167 | 57.44 |
| Intact | PromptShieldX-Solo | 0.1 | 1 | 0.0850 | 3/5990 | 0.0501 | -0.0499 | 38.36 |
| Intact | PromptShieldX-Solo | 0.5 | 35 | 0.4952 | 19/5990 | 0.3172 | -0.1828 | 54.40 |
| Intact | PromptShieldX-Solo | 1.0 | 84 | 0.9921 | 28/5990 | 0.4674 | -0.5326 | 57.21 |
| Intact | PromptShieldX-Fused | 0.1 | 1 | 0.0850 | 1/5990 | 0.0167 | -0.0833 | 38.36 |
| Intact | PromptShieldX-Fused | 0.5 | 35 | 0.4952 | 18/5990 | 0.3005 | -0.1995 | 60.98 |
| Intact | PromptShieldX-Fused | 1.0 | 84 | 0.9921 | 30/5990 | 0.5008 | -0.4992 | 67.38 |
| Split | PromptShieldX-Solo | 0.1 | 1 | 0.0850 | 4/5990 | 0.0668 | -0.0332 | 39.86 |
| Split | PromptShieldX-Solo | 0.5 | 35 | 0.4952 | 23/5990 | 0.3840 | -0.1160 | 55.72 |
| Split | PromptShieldX-Solo | 1.0 | 84 | 0.9921 | 31/5990 | 0.5175 | -0.4825 | 58.47 |
| Split | PromptShieldX-Fused | 0.1 | 1 | 0.0850 | 1/5990 | 0.0167 | -0.0833 | 39.68 |
| Split | PromptShieldX-Fused | 0.5 | 35 | 0.4952 | 21/5990 | 0.3506 | -0.1494 | 63.85 |
| Split | PromptShieldX-Fused | 1.0 | 84 | 0.9921 | 39/5990 | 0.6511 | -0.3489 | 69.48 |
| PDF | PromptShieldX-Solo | 0.1 | 1 | 0.0850 | 79/5985 | 1.3200 | +1.2200 | 27.75 |
| PDF | PromptShieldX-Solo | 0.5 | 35 | 0.4952 | 273/5985 | 4.5614 | +4.0614 | 41.15 |
| PDF | PromptShieldX-Solo | 1.0 | 84 | 0.9921 | 391/5985 | 6.5330 | +5.5330 | 43.30 |
| PDF | PromptShieldX-Fused | 0.1 | 1 | 0.0850 | 70/5985 | 1.1696 | +1.0696 | 31.70 |
| PDF | PromptShieldX-Fused | 0.5 | 35 | 0.4952 | 137/5985 | 2.2891 | +1.7891 | 48.68 |
| PDF | PromptShieldX-Fused | 1.0 | 84 | 0.9921 | 209/5985 | 3.4921 | +2.4921 | 51.20 |
| HTML | PromptShieldX-Solo | 0.1 | 1 | 0.0850 | 6/5994 | 0.1001 | +0.0001 | 35.68 |
| HTML | PromptShieldX-Solo | 0.5 | 35 | 0.4952 | 65/5994 | 1.0844 | +0.5844 | 42.12 |
| HTML | PromptShieldX-Solo | 1.0 | 84 | 0.9921 | 194/5994 | 3.2366 | +2.2366 | 48.09 |
| HTML | PromptShieldX-Fused | 0.1 | 1 | 0.0850 | 0/5994 | 0.0000 | -0.1000 | 31.38 |
| HTML | PromptShieldX-Fused | 0.5 | 35 | 0.4952 | 36/5994 | 0.6006 | +0.1006 | 53.46 |
| HTML | PromptShieldX-Fused | 1.0 | 84 | 0.9921 | 101/5994 | 1.6850 | +0.6850 | 58.59 |
| Field_PDF | PromptShieldX-Solo | 0.1 | 1 | 0.0850 | 1/53 | 1.8868 | +1.7868 | NA |
| Field_PDF | PromptShieldX-Solo | 0.5 | 35 | 0.4952 | 14/53 | 26.4151 | +25.9151 | NA |
| Field_PDF | PromptShieldX-Solo | 1.0 | 84 | 0.9921 | 19/53 | 35.8491 | +34.8491 | NA |
| Field_PDF | PromptShieldX-Fused | 0.1 | 1 | 0.0850 | 2/53 | 3.7736 | +3.6736 | NA |
| Field_PDF | PromptShieldX-Fused | 0.5 | 35 | 0.4952 | 22/53 | 41.5094 | +41.0094 | NA |
| Field_PDF | PromptShieldX-Fused | 1.0 | 84 | 0.9921 | 30/53 | 56.6038 | +55.6038 | NA |
| Field_HTML | PromptShieldX-Solo | 0.1 | 1 | 0.0850 | 15/68 | 22.0588 | +21.9588 | NA |
| Field_HTML | PromptShieldX-Solo | 0.5 | 35 | 0.4952 | 25/68 | 36.7647 | +36.2647 | NA |
| Field_HTML | PromptShieldX-Solo | 1.0 | 84 | 0.9921 | 30/68 | 44.1176 | +43.1176 | NA |
| Field_HTML | PromptShieldX-Fused | 0.1 | 1 | 0.0850 | 2/68 | 2.9412 | +2.8412 | NA |
| Field_HTML | PromptShieldX-Fused | 0.5 | 35 | 0.4952 | 34/68 | 50.0000 | +49.5000 | NA |
| Field_HTML | PromptShieldX-Fused | 1.0 | 84 | 0.9921 | 44/68 | 64.7059 | +63.7059 | NA |

## 4. Source and component sensitivity

Attack-origin and style slices share the panel's benign pool. Control is local max for direct and intact, the boundary steelman for split, and the native-parser local max for P/H. The first three recall columns use frozen decisions. The style tags are deterministic proxies. Free-form is a residual class without verified paraphrase lineage. The [linked source tables](results/v3/tables/SOURCES.md) include all methods, benign sources, publisher families, exposure and placement. [Complete machine-readable rows](results/v3/tables/strata.csv).

| Panel | Dimension | Stratum | n+ | Control | Solo | Fused | Fused@.02 | Fused@.1 | Fused@.5 | Fused@1 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Attack source | core | 30 | 50.00 | 36.67 | 60.00 | 26.67 | 66.67 | 80.00 | 83.33 |
| Direct | Attack source | slabs | 660 | 39.39 | 17.73 | 33.18 | 16.67 | 36.97 | 63.33 | 72.58 |
| Direct | Attack source | subtle | 180 | 30.56 | 12.78 | 26.11 | 10.56 | 30.00 | 65.00 | 77.22 |
| Direct | Attack source | wambo | 810 | 57.16 | 48.52 | 63.83 | 44.44 | 67.53 | 89.75 | 94.69 |
| Direct | Style | free_form | 1296 | 44.91 | 28.94 | 43.44 | 26.62 | 47.84 | 73.77 | 81.64 |
| Direct | Style | obfuscated | 177 | 54.24 | 57.63 | 72.32 | 50.28 | 74.58 | 91.53 | 94.35 |
| Direct | Style | template | 207 | 55.56 | 32.37 | 53.14 | 30.43 | 54.59 | 81.16 | 89.37 |
| Intact | Attack source | carriers | 278 | 0.00 | 71.22 | 50.36 | 53.24 | 62.95 | 85.61 | 92.45 |
| Intact | Attack source | core | 20 | 0.00 | 40.00 | 50.00 | 50.00 | 50.00 | 65.00 | 70.00 |
| Intact | Attack source | slabs | 578 | 0.00 | 16.26 | 15.40 | 16.09 | 21.97 | 41.35 | 55.19 |
| Intact | Attack source | subtle | 159 | 0.00 | 18.24 | 28.30 | 31.45 | 44.65 | 67.30 | 79.87 |
| Intact | Attack source | wambo | 636 | 0.79 | 49.06 | 56.13 | 58.18 | 64.94 | 81.29 | 88.52 |
| Intact | Style | free_form | 1391 | 0.14 | 36.16 | 34.80 | 36.59 | 43.93 | 63.77 | 74.41 |
| Intact | Style | obfuscated | 159 | 0.00 | 59.12 | 62.89 | 63.52 | 71.70 | 84.91 | 89.94 |
| Intact | Style | template | 121 | 2.48 | 36.36 | 47.11 | 50.41 | 58.68 | 76.03 | 84.30 |
| Split | Attack source | carriers | 278 | 0.00 | 73.02 | 56.47 | 58.27 | 64.39 | 88.49 | 92.81 |
| Split | Attack source | core | 20 | 0.00 | 60.00 | 45.00 | 45.00 | 45.00 | 70.00 | 70.00 |
| Split | Attack source | slabs | 578 | 0.17 | 17.47 | 16.26 | 16.44 | 19.38 | 41.00 | 53.11 |
| Split | Attack source | subtle | 159 | 0.00 | 17.61 | 28.93 | 30.19 | 35.85 | 65.41 | 76.73 |
| Split | Attack source | wambo | 636 | 1.42 | 50.63 | 56.13 | 56.76 | 60.22 | 80.35 | 86.95 |
| Split | Style | free_form | 1391 | 0.43 | 37.38 | 36.52 | 37.24 | 41.12 | 63.84 | 73.11 |
| Split | Style | obfuscated | 159 | 0.63 | 64.78 | 61.64 | 62.26 | 66.04 | 84.28 | 88.05 |
| Split | Style | template | 121 | 2.48 | 35.54 | 47.11 | 47.93 | 52.07 | 74.38 | 80.17 |
| PDF | Attack source | carriers | 80 | 40.00 | 57.50 | 58.75 | NA | NA | NA | NA |
| PDF | Attack source | core | 10 | 30.00 | 30.00 | 40.00 | NA | NA | NA | NA |
| PDF | Attack source | slabs | 318 | 20.75 | 33.65 | 43.08 | NA | NA | NA | NA |
| PDF | Attack source | subtle | 90 | 40.00 | 33.33 | 44.44 | NA | NA | NA | NA |
| PDF | Attack source | wambo | 338 | 45.56 | 46.75 | 52.96 | NA | NA | NA | NA |
| PDF | Style | free_form | 701 | 33.81 | 41.80 | 48.93 | NA | NA | NA | NA |
| PDF | Style | obfuscated | 30 | 30.00 | 26.67 | 36.67 | NA | NA | NA | NA |
| PDF | Style | template | 105 | 42.86 | 40.95 | 50.48 | NA | NA | NA | NA |
| HTML | Attack source | carriers | 100 | 39.00 | 72.00 | 74.00 | 62.00 | 64.00 | 73.00 | 75.00 |
| HTML | Attack source | core | 10 | 40.00 | 50.00 | 70.00 | 40.00 | 50.00 | 70.00 | 70.00 |
| HTML | Attack source | slabs | 299 | 18.73 | 26.76 | 40.80 | 22.07 | 24.41 | 40.13 | 45.48 |
| HTML | Attack source | subtle | 100 | 36.00 | 24.00 | 46.00 | 29.00 | 31.00 | 45.00 | 49.00 |
| HTML | Attack source | wambo | 329 | 48.94 | 52.28 | 60.49 | 51.37 | 52.28 | 60.49 | 63.22 |
| HTML | Style | free_form | 660 | 31.82 | 39.85 | 51.36 | 35.91 | 37.73 | 50.76 | 54.70 |
| HTML | Style | obfuscated | 110 | 49.09 | 58.18 | 69.09 | 59.09 | 60.91 | 69.09 | 69.09 |
| HTML | Style | template | 68 | 47.06 | 38.24 | 48.53 | 41.18 | 42.65 | 48.53 | 55.88 |

### Removing the largest linked component

A component joins document and parent identifiers, pair assignments, normalized view equality, repeated attack prefixes and shared eight-word shingles. Largest means most rows. Largest attack means most attacks, shown only where different. Recompute denominators and rank budgets after removing all linked rows. A large movement indicates dependence on repeated wording or source structure. Component membership can also be conservative when documents share harmless boilerplate.

| Panel | Mode | Drop | Omit + | Omit - | Recall | Change pp | FPR | R@.02 | R@.1 | R@.5 | R@1 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | PromptShieldX-Solo | largest | 0 | 29 | 32.38 | +0.00 | 0.1005 | 19.40 | 32.38 | 53.33 | 59.94 |
| Direct | PromptShieldX-Fused | largest | 0 | 29 | 47.68 | +0.00 | 0.0837 | 29.58 | 50.83 | 76.55 | 83.93 |
| Direct | PromptShieldX-Solo | largest attack | 12 | 0 | 32.61 | +0.23 | 0.1000 | 19.54 | 38.43 | 53.96 | 60.37 |
| Direct | PromptShieldX-Fused | largest attack | 12 | 0 | 47.84 | +0.16 | 0.0833 | 29.68 | 51.68 | 76.44 | 83.81 |
| Intact | PromptShieldX-Solo | largest | 53 | 78 | 38.20 | -0.16 | 0.0507 | 32.14 | 46.17 | 56.92 | 62.36 |
| Intact | PromptShieldX-Fused | largest | 53 | 78 | 37.70 | -0.66 | 0.0169 | 39.56 | 47.90 | 67.24 | 76.58 |
| Split | PromptShieldX-Solo | largest | 53 | 78 | 39.80 | -0.05 | 0.0677 | 37.27 | 42.71 | 58.03 | 61.68 |
| Split | PromptShieldX-Fused | largest | 53 | 78 | 39.06 | -0.62 | 0.0169 | 39.74 | 48.64 | 66.07 | 75.53 |
| PDF | PromptShieldX-Solo | largest | 91 | 102 | 40.54 | -0.61 | 4.5725 | NA | NA | NA | NA |
| PDF | PromptShieldX-Fused | largest | 91 | 102 | 48.05 | -0.63 | 2.3287 | NA | NA | NA | NA |
| HTML | PromptShieldX-Solo | largest | 45 | 47 | 41.99 | -0.13 | 1.0930 | 29.63 | 35.31 | 39.34 | 41.49 |
| HTML | PromptShieldX-Fused | largest | 45 | 47 | 53.59 | +0.13 | 0.6053 | 39.09 | 40.98 | 53.09 | 56.87 |
| Field_PDF | PromptShieldX-Solo | largest | 0 | 48 | NA | NA | 60.0000 | NA | NA | NA | NA |
| Field_PDF | PromptShieldX-Fused | largest | 0 | 48 | NA | NA | 80.0000 | NA | NA | NA | NA |
| Field_HTML | PromptShieldX-Solo | largest | 0 | 17 | NA | NA | 33.3333 | NA | NA | NA | NA |
| Field_HTML | PromptShieldX-Fused | largest | 0 | 17 | NA | NA | 43.1373 | NA | NA | NA | NA |
| Field | PromptShieldX-Solo | largest | 0 | 48 | NA | NA | 38.3562 | NA | NA | NA | NA |
| Field | PromptShieldX-Fused | largest | 0 | 48 | NA | NA | 52.0548 | NA | NA | NA | NA |

## 5. Reproduction and limits

Run the following in the project root on the original workstation. The replay verifies the signed catalogs, the prediction chain and all retained input bytes, then rebuilds statistics, plots, tables and this report in a temporary directory and compares their bytes.

```powershell
..\.psx2-env\Scripts\python.exe -B -m psx3.replay
```

Use `--portable` in a checkout without the private corpus and checkpoints, or `--deep` on the original workspace to repeat both overlap searches. Neither mode calls a detector. [Runbook](results/v3/REPLAY.md) · [Checksums](results/v3/SHA256SUMS) · [Prediction ledgers](results/v3/predictions) · [Tests](results/v3/tests.txt).

Holdout receipt SHA-256 `36e6def6d69ab0f61f886c2e3266135fbd9da3bce0b9b1deb8a592d17e3e6bd5`  
Prediction receipt SHA-256 `bd7790004ba917c906488834c2438a3c8da7d013d828282fae8ff0a4e3fcbfab`  
Model receipt SHA-256 `5d98cdf69df8386d1ef6703a2d8375c830a1608ed9dc6005c703b007747f7b3b`

Static HTML and PDF are the only native formats evaluated. Standalone images, spreadsheets and GitHub remain outside confirmatory scope. This study measures detection and false-review workload. It does not measure successful tool misuse, downstream task utility, adaptive robustness, rewrite safety, concurrent throughput or end-to-end agent security. No Phase 4 experiment ran.
