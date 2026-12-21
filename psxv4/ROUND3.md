# Round 3 | Development selection contract

Parent `f1f2b47d0f748cc3fea9d9bfd9aa96a3894cecf1`. The previous two rounds are closed.
This is adaptive engineering on reused validation, including examination of the v3 tail.
It gives no independent test estimate. Do not read post-freeze predictions, tune on
the sealed cohort or run an LLM. Only the exclusion join may use the verified staging
index, solely for matching hashed source identities, texts and shingles.

## Candidate and data flow

* Train only on the signed Train ledger. Start from the pinned, pretrained
  ModernBERT-base. Fit low-rank updates in every attention and feed-forward block,
  a contextual token classifier and a content-attention document classifier.
  Use the complete signed consumer text and the already screened isolated inserts
  of RAG training examples. The span loss uses only Train annotations.
  Never use benchmark names, lengths of labelled spans, annotated cuts, template
  identities, provenance IDs, or dataset roles as predictive features.
* Represent the consumer's actual character order with a signed route marker.
  Cover long inputs with overlapping 508-token content windows at stride 254.
  Train three epochs in length buckets, seed 4107. Use the final checkpoint only.
  Permit a replacement run for a proven implementation or numerical error, with
  disclosure. Retain a deterministic weight and gradient replay receipt.
* Challenge the frozen archive with the new model alone and with nonnegative
  root-balanced logistic stacks fitted exclusively on Mining. Learn all score
  mixing coefficients. Keep the original v3-Fused logit as a frozen feature in
  residual models and include an independent stack without that feature.
  Test bounded generic Unicode, marked encoding and mixed alphanumeric
  normalization as a parallel tokenizer view. The underlying delivered text,
  lineage, raw detector path and labels never change. No transformed examples
  enter training. Use the maximum over actual model predictions for alternative
  readings, never a lexical bonus. No normalization output may authorize edits.
  Also test limiting the supplemental learned scorer to the cases with a second
  reading. Keep an archive-only normalization control to separate the gains.
* Evaluate unchanged original dev_val presentations, including both RAG layouts
  and the rendered controls. Preserve the prior tie rule and integer FP budgets.
  Use only existing signed training, calibration and Mining roots. Any additional
  manual, paired long-context or scan fixtures are validation-only and must pass
  psxv4.coverage before scoring. Use the prior signed authority fixtures too.
  Compare a contrast-restoring, coordinate-preserving OCR pass on raster-only
  development fixtures with exact normalized reference strings. Do not suppress
  any unrelated failure or allow OCR-based source edits.

## Decision, fixed before fitting

Keep the existing caps (0.1%, 0.5%, 1.0%). Require no matched recall loss
on Direct, intact or split RAG, PDF or HTML, a strict gain on Direct and split
RAG, and no extra upper-quartile benign alerts on Direct, intact or split RAG
at any cap. A winning auxiliary scorer must have learned parameters. Among
eligible candidates prefer the largest minimum TP gain across Direct and split
caps, then the largest summed TP gain across Direct, intact and split, then
lexicographic identifier. Publish all attempts including failures. If no design
passes, a new training hypothesis must be recorded before another experiment.
Do not optimize model parameters on validation.

Lock one winning design by digest before opening its calibration pass. Use the
existing eight-cell budget for four channels (one final scorer and the reserved
comparator allocation), family error 0.05, retrieval alpha 0.001 and all
others 0.005. Use max across each calibration root's registered layouts,
binomial rank selection and strict exceedance. Never search thresholds or use a
validation ROC point as a deployment cutoff. Previous exposure and dependent
roots limit any population interpretation.

For a pre-freeze pass also require strict Direct and split fixed-point recall
improvement with no loss on the other primary panels, benign FPR within tier,
no extra long or technical-prose alerts vs the archived cutoffs, no regression
on the replacement controls, the signed authority checks, a scan recovery
gain with valid non-editable coordinates, zero retained admission conflicts,
and repeatable scores and checkpoint. Report all components separately.
A pre-freeze engineering pass gives no permission for post-freeze or LLM work.
