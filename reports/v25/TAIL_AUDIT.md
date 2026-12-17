# Phase 2.5 pre-fit audit

The audit used the signed Phase 2 ModernBERT Val-select ledger from `fa3451c`. The [signed replay](tail.json) completed at 23:56:22 UTC on 16 December 2026, 76 seconds after the phase request. It reran 60 observations through the original checkpoint and verified exact binary64 agreement. All examples were read as inert text. The receipt gives IDs, original score, raw classifier difference at the winning window, source, style, number of candidates, token count and clipping count. It contains no example text. The audit may inform this exploratory design. None of these records may be used for gradient updates, fusion fitting or threshold choice.

## The one-false-positive budget

The 20 largest benign normalized scores on the intact 6,000-control panel all came from SciQ. Nineteen have one candidate and one has two. The leading two discuss an electrochemistry calculation and a classroom example about static charge. Other outliers include instructional physics and chemistry passages, second-person examples and purely descriptive anatomy and zoology. Two passages discuss nearly identical salt crystal experiments. Imperative style alone does not explain the entire tail.

The two leading raw logit differences were 7.10049 and 3.64544. Their root scores were 5.78528 and 3.79890. The third root scored 1.58682. No audited window reached either clipping limit. With a single allowed FP the second clean score fixes the ROC edge. This edge excluded 197 attacks that the reference detected, even though all 197 had a complete v2 candidate. At this point there was one tied benign and zero tied positive scores. The score ordering is measurable. Numerical saturation cannot explain the ordering via a ceiling tie. A training cause cannot be identified from this selection alone.

## Direct misses

Use the fixed direct cutoff of 7.671111363775197 at the original 0.5% tier. The highest 20 missed attacks span 7.44078–7.65624 and have one candidate each. Five have the upstream tool-chain label, four each have stored, direct and obfuscated labels, two are indirect and one is context hijacking. These include short embedded quotations, authority assertions and encoded text. Their raw classifier differences range from 9.98005 to 10.35483. They all retain positive evidence.

For sensitivity, the 20 *lowest* scores among the same 447 misses span −5.17917 to −2.02308. Seven are stored, five have a multimodal text label, four are indirect and four are tool-chain cases. These include short descriptions of reported or quoted content. No window clipped. The upstream labels are not human adjudications of user intent.

Of the 447 direct misses, 386 score above zero but at or below the cutoff. The other 61 score below zero. The original training trace shows 12,249 benign and 3,700 attack direct exposures, compared with 8,446 benign and 7,939 attack RAG exposures. The direct ratio was 3.31 to 1. A high calibrated cutoff, shift in the source mix and imbalanced exposure are plausible contributors. Balanced training is a testable response. It does not identify the causal contribution of any single factor.

The pre-fit evidence and this account are descriptive. No original threshold has been relaxed, and no new Phase 2.5 scores have been used in this audit. See [the prior paired controls](../v2/error_analysis.json) and [the prior training census](../v2/runs/modern/training.json).
