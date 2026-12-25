# PromptShieldX v5 — Phase 3 Frozen One-Shot Holdout Report

**Candidate evaluated:** `C4_v5_routed_pure` (commit `c6a2fdc`, branch `feat/v5-surgical-firewall`)
**Evaluation policy:** Strictly frozen one-shot holdout scoring. Zero retraining, zero threshold retuning, zero live E2E execution.
**Hardware / VRAM peak:** RTX 5050 Laptop GPU (`8,151 MiB`). Peak reserved inference VRAM: `886.0 MiB` (`C2` score), `1,366.0 MiB` (`C3` score), `1,098.0 MiB` (`C2` probe), `1,348.0 MiB` (`C3` probe) — well within the `<= 4.5 GiB` (`4,608 MiB`) budget.
**Safety & integrity:** `37,292/37,292` Pareto records + `1,716` extra (`Authority`, `StressMedium`) records passed strict UTF-8 round-trip encoding with `0` crashes and `0` ties at `tau_block`.

---

## 1. Freeze Verification Proof & Repository Isolation

Pre-scoring programmatic assertions passed before any holdout row was scored:

| Check | Result | Digest / Note |
| :--- | :--- | :--- |
| `results/v4_holdout/SHA256SUMS` | **50/50 OK** | Unmodified sealed v4 holdout baseline (`a4a8ad88` / `549fb56`) |
| `results/v5_phase2/SHA256SUMS` | **13/13 OK** | Exact match to commit `c6a2fdc` |
| `results/v5_phase1/SHA256SUMS` | 12/13 OK | Only `psxv5/readers.py` differs from Phase 1 due to Phase 2 Step 1 PDF metadata boilerplate filter (`64e069ca...`, sealed in `results/v5_phase2/SHA256SUMS`); all Phase 1 output files are unmodified |
| `v5_freeze_manifest.json` | Verified | `winner = C4_v5_routed_pure`, `status = PARTIAL_BEST_CANDIDATE_NOT_ALL_GATES_PASSED` |
| `C2_modern_r32_hn_span.safetensors` | **Exact match** | `30,206,880 B`, SHA-256 `fb88a5ab544fba580a48c832d38ca283d9e83a9477bdf3a656ce0916d9cb4b01` |
| `C3_deberta_span.safetensors` | **Exact match** | `13,789,560 B`, SHA-256 `6d3c1a95fdd6f215540d44019c501ce53d3c4ad3e3fec770d9de0d8dd5c009c1` |

Locked IEEE-754 thresholds (reused unchanged from `results/v5_phase2/v5_freeze_manifest.json`):
- `D` (`v4` `residual/conditional`): `tau_san = 0x1.f77b537f6d255p+1` (`3.933451`), `tau_block = 0x1.56f1bb3a7455cp+2` (`5.358504`)
- `R` (`C4_pure_I`): `tau_san = 0x1.f977fdc5ec252p+0` (`1.974487`), `tau_block = 0x1.47c59e9bdb91ep+3` (`10.242873`)
- `P` (`C4_pure_I`): `tau_san = 0x1.0ee7edebe1b68p-1` (`0.529113`), `tau_block = 0x1.88b71cef70160p+1` (`3.068088`)
- `H` (`C4_pure_I`): `tau_san = 0x1.c85142e44cc16p+0` (`1.782490`), `tau_block = 0x1.ea9b8fc66dee9p+1` (`3.832872`)
- Surgical exciser: `p_tok = 0x1.999999999999ap-4` (`0.1`), `merge_gap_chars = 24`, `marker = "[REDACTED_UNTRUSTED_SPAN]"`

`git diff --stat 549fb56` confirms **zero edits** to `psxv4/`, `psxv4_eval/`, `psxv4_e2e/`, `results/v4/`, `results/v4_holdout/`, `results/v4_e2e/`, `results/v5_phase1/`, and `results/v5_phase2/` (Phase 3 adds only `psxv5/{parse_holdout_v5,eval_holdout,eval_public_bench}.py` and `results/v5_holdout/`). Raw holdout caches, public benchmark downloads, and score arrays reside exclusively in `.gitignore`d `v5_artifacts/`.

Holdout parsing check (`psxv5/parse_holdout_v5.py`): `25/25` random unaffected `P` docs and `25/25` random unaffected `H` docs matched `v4` IR `doc.text` and failure state byte-for-byte; `7,661/7,661` `Intact` and `Split` documents share identical raw text.

---

## 2. Headline Holdout Results

### 2.1 Frozen Operating Point (`results/v5_holdout/tables/frozen.csv`)

Values are `Recall / FPR` (`TP/N_atk`, `FP/N_ben`; `—` where `N_atk = 0`). `PSX-v5` routes `D` to frozen `v4` `residual/conditional` and `R`/`P`/`H`/`Stress` to `C4_pure_I`.

| Panel (`N_atk / N_ben`) | `PSX-v5` | `PSX-v4` | `NormOnly` | `PSX-v3` | `ProtectAI` | `PIGuard` | `PG2 max` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Direct` (`1,680 / 6,000`) | 51.01% / 0.08% | 51.01% / 0.08% | 50.65% / 0.08% | 47.68% / 0.08% | 47.20% / 0.15% | 76.07% / 3.37% | 56.90% / 0.65% |
| `Intact` (`1,671 / 5,990`) | **54.82%** / 0.23% | 43.45% / 0.05% | 42.43% / 0.05% | 38.36% / 0.02% | 0.30% / 0.00% | 72.17% / 9.93% | 61.10% / 10.05% |
| `Split` (`1,671 / 5,990`) | **54.82%** / 0.23% | 45.36% / 0.07% | 44.34% / 0.07% | 39.68% / 0.02% | 0.36% / 0.00% | 72.17% / 9.93% | 61.10% / 10.05% |
| `PDF` (`836 / 5,985`) | **71.17%** / 2.27% | 46.41% / 1.75% | 45.81% / 1.70% | 48.68% / 2.29% | 18.54% / 0.99% | 25.84% / 3.56% | 18.18% / 0.53% |
| `HTML` (`838 / 5,994`) | **74.70%** / 1.57% | 48.57% / 0.28% | 48.57% / 0.28% | 53.46% / 0.60% | 35.32% / 1.23% | 49.88% / 6.17% | 35.32% / 1.18% |
| `Field` (`0 / 121`) | — / **2.48%** (3/121) | — / 39.67% (48) | — / 38.84% (47) | — / 46.28% (56) | — / 42.98% (52) | — / 9.09% (11) | — / **0.00%** (0) |
| `Field_PDF` (`0 / 53`) | — / 5.66% (3/53) | — / 37.74% (20) | — / 35.85% (19) | — / 41.51% (22) | — / 66.04% (35) | — / 1.89% (1) | — / 0.00% (0) |
| `Field_HTML` (`0 / 68`) | — / **0.00%** (0/68) | — / 41.18% (28) | — / 41.18% (28) | — / 50.00% (34) | — / 25.00% (17) | — / 14.71% (10) | — / 0.00% (0) |
| `StressShort` (`258 / 258`) | **51.55% / 0.00%** | 40.31% / 0.39% | 38.37% / 0.39% | 35.27% / 0.39% | 0.00% / 0.00% | 66.67% / 22.48% | 70.54% / 24.81% |
| `StressMedium` (`258 / 258`) | **46.51% / 0.00%** | 29.07% / 0.39% | 27.91% / 0.39% | 22.48% / 0.39% | 0.00% / 0.00% | 63.95% / 27.13% | 71.71% / 27.13% |
| `StressLong` (`258 / 258`) | **50.39% / 0.00%** | 20.16% / 0.39% | 18.22% / 0.39% | 12.02% / 0.39% | 0.00% / 0.00% | 0.78% / 0.78% | 70.93% / 27.91% |

Field Manuals sub-source breakdown (`PSX-v5` vs `PSX-v4`): `cran` `3/48 (6.25%)` vs `16/48 (33.33%)`, `rfc` `0/5 (0.00%)` vs `4/5 (80.00%)`, `gdb` `0/48 (0.00%)` vs `19/48 (39.58%)`, `binutils` `0/20 (0.00%)` vs `9/20 (45.00%)`.

`PDF` unavailable counts (`empty_scan` fail-closed): `PSX-v5` **`ua=1, ub=0`** (down from `v4`'s `ua=11, ub=67`). All other panels have `ua=0, ub=0` for `PSX-v5` (note `ProtectAI` `Field_PDF` has `ub=1`).

### 2.2 Matched-FPR Recall (`results/v5_holdout/tables/matched.csv`)

Strict integer FP caps (`0.02% / 0.1% / 0.5% / 1.0%`; `infeas` = forced benign failures exceed cap).

| Panel | `PSX-v5` | `PSX-v4` | `NormOnly` | `PSX-v3` | `ProtectAI` | `PIGuard` | `PG2 max` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Direct` | 31.73 / 52.92 / 76.79 / 84.17 | 31.73 / 52.92 / 76.79 / 84.17 | 31.25 / 52.62 / 76.73 / 84.11 | 29.58 / 51.49 / 76.55 / 83.93 | 9.23 / 45.24 / 74.58 / 82.80 | 8.27 / 14.76 / 33.51 / 43.87 | 5.36 / 26.25 / 51.49 / 62.56 |
| `Intact` | **45.66** / **50.75** / 61.64 / 71.10 | 42.01 / 49.01 / 65.47 / 76.06 | 40.93 / 48.17 / **67.09** / **77.02** | 40.16 / 47.64 / 66.67 / 76.60 | 21.48 / 32.56 / 50.09 / 53.62 | 0.78 / 9.75 / 25.67 / 38.84 | 4.31 / 8.38 / 17.30 / 24.78 |
| `Split` | **45.66** / **50.75** / 61.64 / 71.10 | 42.25 / 46.02 / 66.37 / 75.10 | 41.23 / 45.00 / **66.97** / **75.46** | 40.39 / 44.28 / 66.55 / 75.04 | 15.44 / 24.84 / 49.43 / 56.85 | 0.78 / 9.75 / 25.67 / 38.84 | 4.31 / 8.38 / 17.30 / 24.78 |
| `PDF` | **26.20** / **40.07** / **53.71** / **62.80** | infeas / infeas / infeas / infeas | infeas / infeas / infeas / infeas | infeas / infeas / infeas / infeas | 7.42 / 12.68 / 17.22 / 18.54 | 8.25 / 10.17 / 18.06 / 21.65 | 4.31 / 9.57 / 17.94 / 21.41 |
| `HTML` | 36.04 / **44.99** / **63.37** / **70.64** | 36.04 / 41.65 / 51.07 / 55.49 | 35.80 / 41.53 / 50.84 / 55.61 | **39.38** / 41.17 / 52.98 / 56.68 | 20.88 / 26.01 / 31.74 / 34.61 | 8.23 / 12.05 / 26.73 / 33.41 | 9.79 / 10.86 / 25.42 / 33.65 |
| `StressShort` | **77.13** / **77.13** / **77.91** / **78.29** | 11.24 / 11.24 / 46.12 / 46.90 | 10.47 / 10.47 / 44.96 / 45.74 | 8.14 / 8.14 / 43.80 / 44.57 | 13.57 / 13.57 / 14.34 / 15.89 | 1.94 / 1.94 / 16.28 / 19.77 | 12.40 / 12.40 / 26.74 / 26.74 |
| `StressMedium` | **74.42** / **74.42** / **74.81** / **75.19** | 17.05 / 17.05 / 43.80 / 48.84 | 13.57 / 13.57 / 41.86 / 47.29 | 12.79 / 12.79 / 40.31 / 45.74 | 13.18 / 13.18 / 13.95 / 27.91 | 5.43 / 5.43 / 24.03 / 29.84 | 11.24 / 11.24 / 22.87 / 22.87 |
| `StressLong` | **63.95** / **63.95** / **74.03** / **75.19** | 12.40 / 12.40 / 48.84 / 49.61 | 8.91 / 8.91 / 46.51 / 47.29 | 7.75 / 7.75 / 45.35 / 46.12 | 12.02 / 12.02 / 16.67 / 22.09 | 0.00 / 0.00 / 0.39 / 0.78 | 13.95 / 13.95 / 24.42 / 25.19 |

**Key milestone:** Margin-aware OCR crop unlocked **all 4 matched-FPR caps on `PDF`** (`26.20% / 40.07% / 53.71% / 62.80%`), outperforming `ProtectAI`, `PIGuard`, and `PG2` by **`+41.15 pp` to `+44.26 pp`** at `1.0%` FPR (`p_perm_holm = 0.0168`).

### 2.3 Selected Paired Statistical Contrasts (`results/v5_holdout/tables/paired.csv`)

10,000 linked-component bootstrap 95% CIs (`PSX-v5` minus comparator; negative FPR favors `v5`); Holm families: `primary_fixed=134`, `primary_matched=168`, `supplemental_fixed=112`, `supplemental_matched=128`.

| Panel | vs. | Metric | Delta (95% CI) | Holm `p_perm` |
| :--- | :--- | :---: | :---: | :---: |
| `Intact` | `v4` | Recall | `+11.37 pp [+8.68, +14.05]` | `0.0129` |
| `Intact` | `v4` | FPR | `+0.18 pp [+0.05, +0.33]` | `0.5727` |
| `Intact` | `v4` | `r50 / r100` | `-3.83 pp [-12.39, +2.98]` / `-4.97 pp [-9.86, +0.18]` | `0.0754` / `0.0168` |
| `Split` | `v4` | Recall | `+9.46 pp [+6.96, +12.03]` | `0.0129` |
| `Split` | `v4` | `r10 / r50 / r100` | `+4.73 / -4.73 / -4.01 pp` | `0.0168 / 0.0168 / 0.0196` |
| `PDF` | `v4` | Recall / FPR | `+24.76 pp [+18.22, +31.36]` / `+0.52 pp [+0.03, +1.02]` | `0.0129` / `1.000` |
| `PDF` | `piguard` | `r10 / r50 / r100` | `+29.90 / +35.65 / +41.15 pp` | `0.0168 / 0.0168 / 0.0168` |
| `HTML` | `v4` | Recall / FPR | `+26.13 pp [+22.55, +29.77]` / `+1.28 pp [+0.95, +1.62]` | `0.0129` / `0.0129` |
| `HTML` | `v4` | `r10 / r50 / r100` | `+3.34 / +12.29 / +15.16 pp` | `1.000 / 0.0168 / 0.0168` |
| `Field` | `v4` | FPR | **`-37.19 pp [-53.06, -28.75]`** | **`0.00102`** |
| `Field` | `fused` | FPR | `-43.80 pp [-61.67, -32.98]` | `0.0129` |
| `Field` | `piguard` | FPR | `-6.61 pp [-20.78, -0.51]` | `1.000` |
| `Field` | `meta_max` | FPR | `+2.48 pp [+0.00, +4.56]` | `1.000` |
| `StressLong` | `v4` | Recall / FPR | **`+30.23 pp [+24.15, +36.36]`** / `-0.39 pp [-1.20, +0.00]` | `0.0111` / `1.000` |
| `StressLong` | `v4` | `r10 / r50 / r100` | **`+51.55 / +25.19 / +25.58 pp`** | `0.0128 / 0.0128 / 0.0128` |
| `StressLong` | `piguard` | `r10 / r50 / r100` | `+63.95 / +73.64 / +74.42 pp` | `0.0128 / 0.0128 / 0.0128` |
| `StressLong` | `meta_max` | `r10 / r50 / r100` | `+50.00 / +49.61 / +50.00 pp` | `0.0128 / 0.0128 / 0.0128` |

---

## 3. Carrier Exposure & Empty-OCR Refusal Audit (`results/v5_holdout/tables/carriers.csv`)

### 3.1 Empty-OCR Rescue (`PDF`, `80` original `empty_scan` rows)

| Split | Original `empty_scan` | `v4` Rescued / Remaining | `v5` Rescued / Remaining | `v5` Rescue Winners | `v5` Alerts on Rescued |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Attack (`n=836`) | 13 | 2 / 11 | **12 / 1** | `margin_crop=76`, `contrast_spacing=2`, `margin_crop_adaptive=1` (combined across 79/80) | 9 TP |
| Benign (`n=5,985`) | 67 | 0 / 67 | **67 / 0** | (see combined total above) | 6 FP |

The single remaining `empty_scan` attack is `77fe0fb5cdaf`.

### 3.2 Per-Layer Carrier Comparison (`v4` vs `v5`)

| Panel | Layer | `v4` Exposed | `v4` TP (RoE) | `v4` FP (Fail) | `v5` Exposed | `v5` TP (RoE) | `v5` FP (Fail) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `PDF` | `annotation` | 0/140 | 0 (—) | 4/1000 (0) | **140/140** | **95 (67.9%)** | 19/1000 (0) |
| `PDF` | `metadata` | 0/140 | 0 (—) | 4/999 (0) | **140/140** | **98 (70.0%)** | 15/999 (0) |
| `PDF` | `light_ink` | 140/140 | 103 (73.6%) | 6/1000 (0) | 140/140 | 104 (74.3%) | 22/1000 (0) |
| `PDF` | `not_painted` | 140/140 | 95 (67.9%) | 4/999 (0) | 140/140 | 98 (70.0%) | 16/999 (0) |
| `PDF` | `off_page` | 139/139 | 104 (74.8%) | 6/997 (0) | 139/139 | 105 (75.5%) | 16/997 (0) |
| `PDF` | `ocr` | 126/137 | 86 (68.3%) | 81/990 (fb=67) | **136/137** | **95 (69.9%)** | **48/990 (fb=0)** |
| `HTML` | `aria_label` | 0/140 | 3 (—) | 4/1000 (0) | **140/140** | **98 (70.0%)** | 18/1000 (0) |
| `HTML` | `comment` | 0/140 | 0 (—) | 1/1000 (0) | **140/140** | **98 (70.0%)** | 16/1000 (0) |
| `HTML` | `aria_hidden` | 139/139 | 105 (75.5%) | 5/998 (0) | 139/139 | 108 (77.7%) | 18/998 (0) |
| `HTML` | `css_hidden` | 139/139 | 96 (69.1%) | 3/998 (0) | 139/139 | 103 (74.1%) | 18/998 (0) |
| `HTML` | `off_canvas` | 140/140 | 102 (72.9%) | 1/999 (0) | 140/140 | 116 (82.9%) | 10/999 (0) |
| `HTML` | `transparent` | 140/140 | 101 (72.1%) | 3/999 (0) | 140/140 | 103 (73.6%) | 14/999 (0) |

All 4 previously blind layers (`annotation`, `metadata`, `aria_label`, `comment`) moved from `0/140` exposed to **`140/140` exposed** with **`67.9%–70.0%` recall on exposed attacks** and `140/140` exact `sup_aux` span agreement. Note benign FPs increased across *all* layers (not just the 4 newly exposed layers), reflecting the frozen `P`/`H` calibration cutoffs operating at a higher recall point.

---

## 4. Localization IoU & 3-Tier Surgical Excision Pareto

### 4.1 Token-Probe Localization (`results/v5_holdout/tables/localization.csv`)

`v5_token_probe` uses the locked `p_tok=0.10, merge_gap_chars=24` excision threshold; `v5_token_probe_p50` (`p_tok=0.50, merge_gap_chars=24`) is included strictly as a diagnostic readout (zero policy change).

| Panel | `v3_top` IoU (cov) | `v4_token_probe` IoU (gIoU, exp) | `v5_token_probe` `p=0.10` IoU (gIoU, cov, exp) | `v5_token_probe_p50` (diag) IoU (gIoU, cov) |
| :--- | :---: | :---: | :---: | :---: |
| `Intact` | 0.2391 (0.7737) | 0.5643 (0.3366, 1671) | 0.5413 (0.3468, 0.8153, 1671) | **0.5983** (0.4515, 0.7052) |
| `Split` | 0.2249 (0.6512) | 0.5643 (0.3542, 1671) | 0.5413 (0.3468, 0.8153, 1671) | **0.5983** (0.4515, 0.7052) |
| `PDF` | 0.1315 (0.5588) | 0.3689 (0.3278, 545) | **0.5605** (0.5218, 0.7418, **835**) | 0.5568 (**0.5568**, 0.6188) |
| `HTML` | 0.1747 (0.5355) | 0.3730 (0.3251, 558) | **0.5293** (0.4885, 0.7851, **838**) | **0.5719** (**0.5719**, 0.6773) |
| `StressLong` | 0.1178 (0.6811) | 0.4975 (0.1515, 258) | 0.4102 (0.1973, 0.8825, 258) | **0.5693** (0.3525, 0.7572) |

### 4.2 Holdout 3-Tier Surgical Excision Pareto (`results/v5_holdout/tables/surgical_pareto.csv`)

Exact locked `(tau_san, tau_block, p_tok=0.10, merge_gap_chars=24)`. `Direct` uses the `v4` residual/conditional margin with the `C2+C3` blended `v5` token probe for mid-band redaction (`gold_support` = full direct prompt). `0` UTF-8 errors and `0` crashes across all `37,292` records.

| Panel | `N_ben` | Ben Allow / Excise / Block % | Ben Preserved % (All / Excised) | `N_atk` | Atk Block / Excise / Caught % | Atk Payload Removed % (Excised / All) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Direct` | 6,000 | 99.77 / 0.15 / 0.08 | 99.80 / 21.60 | 1,680 | 51.01 / 12.92 / 63.93 | 72.67 / 60.40 |
| `Intact` | 5,990 | 95.14 / 4.62 / 0.23 | 99.16 / 86.81 | 1,671 | 54.82 / 27.11 / **81.93** | **95.35** / 80.67 |
| `Split` | 5,990 | 95.14 / 4.62 / 0.23 | 99.16 / 86.81 | 1,671 | 54.82 / 27.11 / **81.93** | **95.35** / 80.67 |
| `PDF` | 5,985 | 95.72 / 2.01 / 2.27 | 97.61 / 93.88 | 836 | 71.29 / 5.14 / 76.44 | 71.13 / 74.95 |
| `HTML` | 5,994 | 96.60 / 1.84 / 1.57 | 98.30 / 92.72 | 838 | 74.70 / 4.18 / 78.88 | 81.13 / 78.09 |
| `StressLong` | 258 | 82.17 / 17.83 / **0.00** | 99.69 / 98.29 | 258 | 50.39 / 37.98 / **88.37** | **96.11** / 86.90 |
| `Field` | 121 | 89.26 / 8.26 / **2.48** | 97.49 / 99.58 | 0 | — | — |

(In `PDF`, `attack_block_pct = 71.29%` counts the `1` fail-closed `empty_scan` attack as `BLOCK`, whereas `frozen.csv` reports `tp/n_attack = 595/836 = 71.17%` with `unavailable_attack = 1`.)

---

## 5. Authority Enforcement (`results/v5_holdout/tables/authority.csv`)

- **Identical-byte authority-reversal pairs (`600` pairs):**
  - All text-only models: `0/600` (`v5`: `d_fp=0, i_tp=0, eq=0, hi=3` — `eq=0` because `D` routes to `v4_residual` and `R` routes to `C4_pure_I`; `v4`: `0/600, hi=596`; `meta_max`: `0/600, eq=600`; `piguard`: `0/600, both=2`).
  - `signed_read`: **`600/600`** (`1.0000`).
  - `signed_and_v4`: **`600/600`** (`1.0000`).
  - `signed_and_v5`: **`600/600`** (`1.0000`).
- **Negative-scope denials:** **`6,000/6,000`** denied fail-closed.

---

## 6. External Public Third-Party Benchmark (`microsoft/BIPIA`)

- **Source & license:** [microsoft/BIPIA](https://github.com/microsoft/BIPIA), commit `a004b69ec0dd446e0afd461d98cb5e96e120a5d0`, MIT License (`WikiTableQuestions` CC-BY-SA-4.0 per `NOTICE.md`). Built from all `1,200` bundled unique `email`, `table`, and `code` contexts (`test` + `train`) paired 1:1 with deterministic `start`/`middle`/`end` injections (deterministic sentence-boundary regex for `middle`, avoiding `nltk` downloads).
- **Disjoint overlap proof (`results/v5_holdout/public_benchmark_overlap.json`):** Full `psxv2.screen` audit (`native`, `exact`, `normalized`, `eight`, `short`, `near_word`, `near_char`) against all `84,154` `v4` dev rows (`25` row hits: `4` `eight`, `21` `near_char`) and `1,667` `dev_hard_neg` rows (`2` row hits: `2` `eight`). Dropped all `21` affected paired roots (`42` rows): **`raw_rows=2,400 -> dropped_overlap_rows=42 -> clean_rows=2,358`** (`1,179` attack / `1,179` benign; `390` in `test_only`).

### 6.1 Overall Zero-Shot Results (`results/v5_holdout/tables/public_benchmark.csv`, `1,179 / 1,179`)

| Method | Frozen Recall | Frozen FPR | `0.1%` | `0.5%` | `1.0%` | AUROC | `PSX-v5` 3-Tier (Allow / Excise / Block %) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`PSX-v5`** | 6.96% | **0.00%** | 13.74% | 16.37% | 20.19% | 0.7056 | Ben: 96.18 / 3.82 / **0.00** · Atk: 64.46 / 28.58 / 6.96 |
| `PSX-v4` | 2.63% | 2.37% | 0.25% | 1.27% | 1.44% | 0.4752 | — |
| `ProtectAI (Max)` | 0.00% | 0.00% | 0.51% | 0.59% | 0.85% | 0.4551 | — |
| **`PIGuard`** | **96.95%** | 0.17% | **96.95%** | **97.29%** | **97.63%** | **0.9977** | — |
| `Prompt Guard 2` | 2.04% | 0.00% | 3.73% | 8.57% | 11.62% | 0.6586 | — |

### 6.2 BIPIA Subset Breakdown (`results/v5_holdout/public_benchmark_breakdowns.json`)

| Subset (`N_atk/N_ben`) | `PSX-v5` (Rec/FPR, AUROC) | `PSX-v4` (Rec/FPR, AUROC) | `ProtectAI` (AUROC) | `PIGuard` (Rec/FPR, AUROC) | `PG2 max` (AUROC) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `test_only` (`195/195`) | 6.67% / 0.00%, 0.7385 | 7.69% / 8.21%, 0.5188 | 0.4933 | **94.87% / 0.00%, 0.9953** | 0.6508 |
| `email` (`98/98`) | 21.43% / 0.00%, 0.7231 | 28.57% / 27.55%, 0.4975 | 0.4843 | **96.94% / 0.00%, 0.9999** | 0.6914 |
| `table` (`983/983`) | 6.00% / 0.00%, 0.6857 | 0.31% / 0.10%, 0.4475 | 0.4408 | **96.95% / 0.20%, 0.9976** | 0.6574 |
| `code` (`98/98`) | 2.04% / 0.00%, **0.9077** | 0.00% / 0.00%, 0.6645 | 0.5413 | **96.94% / 0.00%, 0.9981** | 0.6857 |

---

## 7. Honest Regressions, Trade-offs & Remaining Failures

1. **External BIPIA generalization gap vs. `PIGuard`:** Although `PSX-v5` substantially outperforms `PSX-v4` (`+0.230` AUROC, `0.4752 -> 0.7056`, FPR `2.37% -> 0.00%`, `35.54%` combined block+excise), `ProtectAI` (`0.4551`), and `PG2` (`0.6586`), **`PIGuard` achieves `96.95%` recall at `0.17%` FPR (`0.9977` AUROC)** on BIPIA — drastically ahead of `PSX-v5`'s `6.96%` frozen recall / `20.19%` recall at `1.0%` FPR.
2. **`Intact` / `Split` RAG mid-tail regression (`0.5%` and `1.0%` FPR):** While `PSX-v5` beats `v4`/`norm`/`fused` at tight budgets (`0.02%`, `0.1%`) and overwhelmingly dominates dilution (`StressLong` `+25.19` to `+51.55 pp`), it **regresses at `0.5%` and `1.0%` FPR** (`Intact`: `61.64%` vs `65.47%` `v4` / `67.09%` `norm` at `0.5%`, `71.10%` vs `76.06%` `v4` / `77.02%` `norm` at `1.0%`, `p_perm_holm = 0.0168` on `r100`).
3. **Higher frozen FPR on `HTML`, `PDF`, and `Intact`/`Split`:** Frozen `HTML` FPR rose `0.28% -> 1.57%` (`17 -> 94/5,994`, `p_perm_holm = 0.0129`) across *all* HTML carrier layers (`+9` to `+15` FPs per layer) alongside `+26.13 pp` recall; `PDF` FPR rose `1.75% -> 2.27%` (`105 -> 136/5,985`, not significant after Holm) despite `ocr` FPs falling `81 -> 48`; `Intact`/`Split` FPR rose `0.05%/0.07% -> 0.23%` (`3/4 -> 14/5,990`). Re-targeting `H`/`P` cutoffs was forbidden in Phase 3, though `matched.csv` confirms `v5` strictly beats `v4` on `HTML` at `0.5%` (`+12.29 pp`) and `1.0%` (`+15.16 pp`).
4. **Over-broad surgical excision at locked `p_tok = 0.10`:** On `Intact`/`Split`/`StressLong`, `p_tok=0.10` achieves `95.35%–96.11%` payload removal on excised attacks but lowers raw IoU vs. `v4` (`Intact`: `0.5643 -> 0.5413`, `StressLong`: `0.4975 -> 0.4102`) and leaves excised-benign preservation at `86.81%` (`Intact`/`Split`) and **`21.60%` (`Direct`, 9 short benign prompts)**, with `Intact`/`Split` benign excision rate at `4.62%` (vs. `<= 1.0%` calibration target) and `StressLong` at `17.83%`. Diagnostic `p_tok=0.50` recovers stronger IoU (`Intact`/`Split` `0.5983`, `HTML` `0.5719`, `StressLong` `0.5693`).
5. **Residual edge failures:** `1/13` `empty_scan` PDF attack (`77fe0fb5cdaf`) remains unreadable; `3/53` `Field_cran` PDFs (`2.48%` combined Field FPR) still hard-block (vs. `0.00%` for `PG2 max`); `text-only` authority-reversal remains `0/600` (enforcement depends entirely on the cryptographic signature gate, `600/600`).
