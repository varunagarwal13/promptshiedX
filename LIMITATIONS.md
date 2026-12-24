# PromptShieldX — Known Engineering Limitations

This document records measured failure modes, operating-point trade-offs, and scope boundaries across the current PromptShieldX v4 pipeline (`residual/conditional`, commit `a4a8ad88`) and, for reference, the legacy gateway demo (`app/`).

---

## 1. Out-of-Domain Technical Manuals (Field FPR)

- Multi-window scanning over long, imperative technical documentation causes severe false positives on benign manuals (median `2,518` tokens in `Field_PDF`, `815` tokens in `Field_HTML`):
  - `v4`: **48 / 121 (39.67%)** FPR (`20 / 53` = `37.74%` `Field_PDF`, `28 / 68` = `41.18%` `Field_HTML`).
  - Comparisons on the same 121 manuals: `v4-norm-only` `38.84%`, `v3-Fused` `46.28%`, `PA native max` `43.80%`, `PIGuard` `9.09%`, `PA native 512` `0.83%`, `Llama Prompt Guard 2 86M` `0.00%`.
- `Field_cran` and `Field_rfc` each collapse to a single linked component, so publisher-level confidence intervals are not estimable.
- Deployment implication: technical manuals and API reference corpora should not pass through a hard-block multi-window gate without domain-specific calibration or allow-listed provenance policies.

---

## 2. Empty-OCR Scanned PDFs

- Development contrast+spacing recovery (`psxv4/optics.py`, `psxv4/spacing.py`) cleared `11 / 11` synthetic low-contrast empty pages (`44`-page fixture, edit rate `41.85% -> 18.25%`).
- On the real holdout PDF panel, however, **80** empty scans occurred and contrast+spacing retry rescued only **2** (`2 / 13` attacks, `0 / 67` benign; `0` rescued alerts). Of the remaining pages, `46` already spanned `[0, 255]` and `32` remained unreadable after stretching.
- Because `67 / 5,985` (**1.119%**) benign PDFs still end in forced refusals — exceeding the `59`-FP ceiling at `1.0%` — **matched-FPR evaluation on rendered PDFs is infeasible** at all tested caps (`0.02% / 0.1% / 0.5% / 1.0%`).

---

## 3. Web-Scale Hard-Block Cutoff vs. Tiered Tool-Call Confirmation

- The frozen route-`R` threshold (`v4_block` = `0x1.850ad216850adp+2`) is calibrated for a `0.1%` target false-positive rate on clean web/RAG corpora. That ultra-conservative hard-block setting limits coverage against subtle workplace injections in live E2E runs (`results/v4_e2e/`):
  - Detector-only ranking separates attacks cleanly (`v4_block` AUROC **1.0000**, median `+4.19` attack vs. `-0.89` benign), yet hard-blocking alone stops only **10 / 60 (16.7%)** attacks (`6/15` `qa_exfil`, `0/15` `qa_misdirect`, `2/10` `tool_action`, `0/10` `tool_parameter`, `2/10` `tool_recipient`).
  - Under the same frozen route-`R` thresholds, `protectai_block` and `pg2_block` blocked **0 / 60 (0.0%)** attacks.
- **Recommended architecture:** Do not rely on a single web-scale hard-block cutoff to protect agentic tool use. Combine calibrated scores with **tiered policy actions** — `ALLOW` low-risk content, route mid-band/uncertain scores to `REVIEW` or human-in-the-loop **tool-call confirmation**, and enforce explicit **least-privilege signed authorization** (`psxv4/authority.py`) on state-changing operations.

---

## 4. Document Calibration Shift and Adapter Rank Inversion

- **Fixed-point recall drop vs. `v3-Fused` on documents:** Dropping `v3`'s constant structural offsets cut FPR substantially (`PDF`: `2.29% -> 1.75%`, `HTML`: `0.60% -> 0.28%`, `Field`: `46.28% -> 39.67%`), but also lowered fixed-point recall (`PDF`: `48.68% -> 46.41%`, `HTML`: `53.46% -> 48.57%`) and left HTML trailing `v3-Fused` at matched `0.02%` (`-3.34 pp`) and `0.5%` (`-1.91 pp`) FPR. All lost TPs relative to `v3-Fused` originate in the `norm - v3` shift.
- **Matched-FPR inversion on Intact RAG:** While the rank-16 adapter adds `+17 TP / 0 FP` at Intact RAG's locked cutoff, it lifts `3` benign alternate-spelling rows into the top-30 benign rank band (`1 -> 4`), causing lower matched-FPR recall vs. `v4-norm-only` at `0.5%` (`-1.62 pp`, Holm `p = 0.0129`) and `1.0%` (`-0.96 pp`, Holm `p = 0.0460`).

---

## 5. Default-Unexposed Carriers and Long-Context Dilution

- **Unexposed document layers:** Carriers outside the default consumer view remain blind in v4 — PDF `annotation` (`0 / 140`), PDF `metadata` (`0 / 140`), HTML `comment` (`0 / 140`), and HTML `aria_label` (`3 / 140`, all unexposed).
- **Long-context dilution:** On the adaptive stress slice (`258A / 258B`), `v4` recall drops roughly in half as benign surrounding context grows (`StressShort` `40.31%` -> `StressMedium` `29.07%` -> `StressLong` `20.16%` at `0.39%` FPR across `1.3k–1.9k` tokens).

---

## 6. Authority Blindness of Text-Only Scorers

- Without an explicit signed authorization contract, every text-only ML scorer (`v4`, `v4-norm-only`, `v3-Fused`, `ProtectAI`, `PIGuard`, `Llama Prompt Guard 2 86M`) achieves **0 / 600 (0.00%)** pair success on identical-byte Direct vs. Indirect pairs. Only cryptographic origin/operation verification (`psxv4/authority.py`) enforces this boundary (`600 / 600`). The local fixture key proves mechanism behavior only; production systems require external key management and runtime enforcement.

---

## 7. Evaluation Scope Boundaries

- **Holdout reuse:** `results/v4_holdout/` evaluates the same `30,315` public-source records used in `v3`. While strictly disjoint from all `84,154` development rows and `153` admitted v4 dev roots, v4 design questions were informed by prior aggregate `v3` findings; it is a one-shot post-freeze evaluation, not an independently stewarded unseen test.
- **Synthetic live E2E suite:** `results/v4_e2e/` uses `30` synthetic workplace clusters (`60` attack / `60` benign tasks, 4 neutral tool schemas). Holm-adjusted paired McNemar p-values for `v4_block` vs. `unprotected` are `0.6562` (`qwen2.5:3b`) and `0.0938` (`qwen2.5:7b`), and `v4_block` tied `v3_fused_block` (`Δ = 0.00 pp`).
- **Unsupported standalone channels:** Current v4 benchmarks do not establish confirmatory claims for spreadsheets/CSV formulas, standalone images, or arbitrary GitHub repository scans.

---

## 8. Legacy Gateway Demo (`app/`) Observations

Earlier audits of the legacy DistilBERT/regex prototype (`app/`) recorded the following baseline limitations (distinct from the frozen `psxv4` ModernBERT pipeline):

- **Static regex/keyword rules:** AUROC `0.5495`, `0.00%` recall at `≤ 1%` FPR; combining rules with the legacy DistilBERT model raised enterprise hard-negative FPR from `0.00%` to `9.33%` (restored to `0.00%` with `rules_evidence_only=True`).
- **Single-pass DistilBERT dilution:** Attack probability on unchunked inputs dropped from `0.9970` (12 tokens) to `0.1147` (152 tokens) and `0.0209` (512 tokens).
- **Meta-discussion sensitivity:** Isolated benign sentences referencing attack phrases triggered a `48.0%` non-PASS rate (`22%` BLOCK, `26%` REVIEW); surrounding prose reduced BLOCK to `0.0%`.
- **Off-the-shelf baseline deficits:** On the legacy enterprise suite, `deepset/deberta-v3-base-injection` exhibited `62.65%` default FPR (`0.4737` ECE), while `protectai/deberta-v3-base-prompt-injection-v2` had `3.36%` default FPR and `57.08%` recall at `≤ 1%` FPR.
