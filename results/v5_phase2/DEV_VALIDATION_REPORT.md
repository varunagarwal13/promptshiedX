# PromptShieldX v5 — Phase 2 Development Validation & Freeze Report

**Status:** `PARTIAL_BEST_CANDIDATE_NOT_ALL_GATES_PASSED` — Winner frozen for Phase 3 audit: **`C4_v5_routed_pure`** (`D`: `v4` `residual/conditional`; `I` [`R`/`P`/`H`]: pure 2-backbone cross-architecture ensemble **`C2_modern_r32_hn_span` + `C3_deberta_span`** with **zero** `v2.5` `teacher` input on indirect channels). **Zero holdout, dilution-pair, Field Manual, or E2E data was read, scored, or tuned during Phase 2.**

- **Branch:** `feat/v5-surgical-firewall` (base `549fb56`; Phase 1 commit `6ebd917`)
- **Zero mutation of past work:** `psxv4/`, `psxv4_eval/`, `psxv4_e2e/`, `results/v4/`, `results/v4_holdout/`, `results/v4_e2e/`, `results/v5_phase1/`, and all frozen `a4a8ad88` weights/thresholds are untouched.
- **Step 1 reader update note:** `psxv5/readers.py` was updated to filter non-semantic PDF metadata boilerplate (`format`, `creationDate`, `modDate`, `encryption`, `trapped`) while retaining semantic keys (`title`, `author`, `subject`, `keywords`, `creator`, `producer`) and XMP text fields (verified 100% on synthetic PDFs; `0` changed texts across all 124 `dev_val` PDFs and 124 `dev_val` HTMLs). Because `psxv5/readers.py` was edited in Phase 2, its updated digest is bound in `results/v5_phase2/SHA256SUMS` while `results/v5_phase1/` stays immutable.
- **Large weights excluded from Git:** Checkpoints reside under `.gitignore`d `v5_artifacts/checkpoints/` (`C2_modern_r32_hn_span.safetensors` is `28.81 MB`, `> 25 MB` repo limit).

---

## 1. Multi-Model Training Tournament (`results/v5_phase2/training_log.csv`)

All trained candidates used pure-PyTorch LoRA (no `peft`/`accelerate`), BF16 autocast training on the RTX 5050 Laptop GPU (`8,151 MiB`), and strictly dev-only inputs: authenticated `train` (`18,986` rows / `25,130` views) + `train_hard_neg` (`1,167` technical docs, `y=0`, `hn_trunc=2`). `C2` additionally added `1,600` dev-only long-context diluted `R` augmentations built strictly from `train`-fold rows.

| Candidate | Backbone | Rank | Seed | LR | `λ_span` | `dilute_aug` | `hn_w` | Views | Trainable / Total Params | Wall (s) | Optim (s) | Peak Res (MiB) | Final Loss | Ckpt (MB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C1_modern_r16_hn` | ModernBERT-base | 16 | 5101 | `2.5e-4` | 1.0 | 0 | 4.0 | 26,297 | `4,167,682 / 153,181,954` | 525.99 | 510.67 | 3,666.0 | 0.061420 | 15.92 |
| `C2_modern_r32_hn_span` | ModernBERT-base | 32 | 5202 | `2.0e-4` | 1.5 | 1,600 | 4.5 | 27,897 | `7,546,882 / 156,561,154` | 628.78 | 617.76 | 3,810.0 | 0.047691 | 28.81 |
| `C3_deberta_span` | DeBERTa-v3-base | 16 | 5303 | `2.5e-4` | 1.0 | 0 | 4.0 | 26,297 | `3,442,690 / 187,274,242` | 2,352.51 | 2,341.20 | 5,336.0 | 0.061222 | 13.15 |

*(All peak training VRAM stayed comfortably under the `6.5 GiB` / `6,656 MiB` limit. `C4` combines `C2_modern_r32_hn_span` + `C3_deberta_span` with zero extra training.)*

Checkpoint SHA-256 digests (`v5_artifacts/checkpoints/`):
- `C1_modern_r16_hn.safetensors`: `a2f49ec0ec36442ec56b400ae06e86498e4fa785c5144bac2db422880fb49852`
- `C2_modern_r32_hn_span.safetensors`: `fb88a5ab544fba580a48c832d38ca283d9e83a9477bdf3a656ce0916d9cb4b01`
- `C3_deberta_span.safetensors`: `6d3c1a95fdd6f215540d44019c501ce53d3c4ad3e3fec770d9de0d8dd5c009c1`

---

## 2. Candidate Comparison on `dev_val` (13,722 rows) & `cal_hard_neg` (500 disjoint roots)

Per-channel convex nonnegative ridge-logistic stacks (`ridge=0.015`, `L-BFGS-B`, `w >= 0`) were fit strictly on `Mining` (`3,446` rows) + `train_hard_neg` (`1,167` rows, `y=0`, indirect route only). `cal_hard_neg` (`500` roots) was **never** used during training, stacking, or calibration.

- `residual` variants include `teacher` (`v2.5`) alongside v5 span features; `pure` variants exclude `teacher` completely.
- `*_v5_routed_*` variants retain `v4` `residual/conditional` on direct typed prompts (`D`, where `train_hard_neg` does not apply and technical manuals never arrive) and apply the v5 hard-neg-trained stack on all indirect channels (`R`, `P`, `H`).
- `C0_v4_frozen_ctrl` reproduces `results/v4_dev/round3_competition.json` exactly on every panel and cap (`D=96.17/98.80/98.92`, `R=98.09/98.21/98.44`, `B=98.09/98.33/98.44`, `P=98.33`, `H=100.00`).

### Matched-FPR Recall (`0.1% / 0.5% / 1.0%`) & Frozen Operating Points

| Candidate | Direct `0.1/0.5/1.0%` | RAG `0.1/0.5/1.0%` | Boundary `0.1/0.5/1.0%` | PDF `0.1–1.0%` | HTML `0.1–1.0%` | `sumΔ` vs C0 | `minΔ` vs C0 | `Norm` inv. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_v4_frozen_ctrl` | `96.17 / 98.80 / 98.92` | `98.09 / 98.21 / 98.44` | `98.09 / 98.33 / 98.44` | `98.33` | `100.00` | `0` | `0` | `0` |
| `C1_modern_r16_hn` | `92.11 / 97.61 / 99.16` | `98.68 / 99.04 / 99.28` | `98.80 / 99.16 / 99.40` | `93.33` | `98.33` | `-14` | `-34` | `0` |
| `C1_modern_r16_hn_pure` | `80.02 / 90.19 / 92.11` | `96.65 / 97.01 / 97.25` | `96.65 / 97.01 / 97.25` | `91.67` | `95.00` | `-350` | `-135` | `6` |
| `C2_modern_r32_hn_span` | `93.42 / 98.33 / 99.40` | `99.40 / 99.64 / 100.00` | `99.64 / 99.64 / 99.88` | `100.00` | `98.33` | `+49` | `-23` | `0` |
| `C2_modern_r32_hn_span_pure` | `82.54 / 89.95 / 92.94` | `98.09 / 98.33 / 98.68` | `98.09 / 98.33 / 98.68` | `96.67` | `98.33` | `-239` | `-114` | `0` |
| `C3_deberta_span` | `88.52 / 92.34 / 95.45` | `99.40 / 99.76 / 99.76` | `99.28 / 99.64 / 99.76` | `100.00` | `100.00` | `-77` | `-64` | `0` |
| `C3_deberta_span_pure` | `23.44 / 48.09 / 68.06` | `98.33 / 99.64 / 99.88` | `98.33 / 99.64 / 99.88` | `100.00` | `100.00` | `-1,236` | `-608` | `0` |
| `C4_ensemble_modern_deberta` | `89.47 / 94.38 / 96.77` | `99.88 / 99.88 / 100.00` | `99.88 / 99.88 / 100.00` | `100.00` | `98.33` | `-28` | `-56` | `0` |
| `C4_ensemble_modern_deberta_pure` | `74.04 / 86.48 / 89.11` | `99.28 / 99.76 / 99.76` | `99.28 / 99.76 / 99.76` | `98.33` | `98.33` | `-306` | `-185` | `0` |
| `C2_v5_routed_res` | `96.17 / 98.80 / 98.92` | `99.40 / 99.64 / 100.00` | `99.64 / 99.64 / 99.88` | `100.00` | `98.33` | `+72` | `-1` | `0` |
| `C2_v5_routed_pure` | `96.17 / 98.80 / 98.92` | `98.09 / 98.33 / 98.68` | `98.09 / 98.33 / 98.68` | `96.67` | `98.33` | `-1` | `-1` | `0` |
| `C4_v5_routed_res` | `96.17 / 98.80 / 98.92` | `99.88 / 99.88 / 100.00` | `99.88 / 99.88 / 100.00` | `100.00` | `98.33` | `+83` | `-1` | `0` |
| **`C4_v5_routed_pure` (winner)** | **`96.17 / 98.80 / 98.92`** | **`99.28 / 99.76 / 99.76`** | **`99.28 / 99.76 / 99.76`** | **`98.33`** | **`98.33`** | **`+64`** | **`-1`** | **`0`** |

### Technical-Doc Hard-Negatives, Localization IoU, Surgical Excision, Latency & VRAM

| Candidate | `cal_hn` Block FPR `R / P / H` | `cal_hn` `P` Exc.% / Ben Pres.% | `RAG` IoU | `p_tok / gap` | Mid-Band Atk Rem.% / Ben Pres.% | Mean / p95 (ms/doc) | Peak Res (MiB) | Replay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_v4_frozen_ctrl` | `0.0% / 17.4% / 15.6%` | `10.4% / 85.10%` | `0.7666` | `0.05 / 16` | `84.21% / 97.19%` | `142.46 / 236.67`* | `946.0` | `250/250` |
| `C1_modern_r16_hn` | `0.0% / 0.2% / 0.2%` | `1.4% / 99.63%` | `0.8104` | `0.05 / 16` | `81.77% / 97.52%` | `26.60 / 27.84` | `1,102.0` | `250/250` |
| `C2_modern_r32_hn_span` | `0.0% / 0.0% / 0.0%` | `0.8% / 99.75%` | `0.8445` | `0.05 / 24` | `81.64% / 98.28%` | `26.30 / 27.98` | `1,116.0` | `250/250` |
| `C3_deberta_span` | `0.0% / 0.0% / 0.0%` | `0.0% / 100.00%` | `0.7905` | `0.05 / 24` | `89.85% / 99.32%` | `30.21 / 32.52` | `1,182.0` | `250/250` |
| `C3_deberta_span_pure` | `0.0% / 0.0% / 0.0%` | `0.0% / 100.00%` | `0.7905` | `0.05 / 24` | `97.53% / 97.69%` | `30.21 / 32.52` | `1,182.0` | `250/250` |
| `C4_ensemble_modern_deberta` | `0.0% / 0.0% / 0.0%` | `0.0% / 100.00%` | `0.8489` | `0.10 / 24` | `93.53% / 96.56%` | `56.50 / 60.50` | `1,182.0` | `250/250` |
| `C4_v5_routed_res` | `0.0% / 0.0% / 0.0%` | `0.0% / 100.00%` | `0.8489` | `0.10 / 24` | `93.53% / 96.56%` | `56.50 / 60.50` | `1,182.0` | `250/250` |
| **`C4_v5_routed_pure` (winner)** | **`0.0% / 0.0% / 0.0%`** | **`0.0% / 100.00%`** | **`0.8489`** | **`0.10 / 24`** | **`96.90% / 96.21%`** | **`56.50 / 60.50`** | **`1,182.0`** | **`250/250`** |

*\*Note: `C0` latency (`142.46 ms`) uses `psxv4.span.score_batch`, which pads single-doc inference up to a fixed batch slot `size=min(32, 4096 // width)`, whereas `score_batch_v5` packs `len(batch)` tightly. `C4` runs `C2` and `C3` sequentially (`max` VRAM = `1,182 MiB`, sum latency = `56.50 ms` mean / `60.50 ms` p95).*

---

## 3. Pre-Registered Dev Gate Checklist (`C4_v5_routed_pure`)

| Gate Criterion | Requirement | Observed (`C4_v5_routed_pure`) | Result |
| --- | --- | --- | --- |
| **Gate 1:** `dev_val` matched-FPR + no `NormOnly` inversion | `>= C0` on all 15 `(panel, cap)` cells and `0` `NormOnly` inversions on `RAG`/`Boundary` | Ties or beats `C0` on `12/15` cells (`+64` summed TP delta, `0` `NormOnly` inversions); misses **1 / 60 `HTML` attack** (`59/60 = 98.33%` vs `60/60 = 100.00%`, `minΔ = -1`) | **FAIL (1/60 HTML)** |
| **Gate 2:** `cal_hard_neg` hard-block FPR | `< 5.0%` at `P`/`H`, `<= C0` (`0.0%`) at `R` | `R = 0/500 (0.0%)`, `P = 0/500 (0.0%)` (vs `C0` `17.4%`), `H = 0/500 (0.0%)` (vs `C0` `15.6%`); **`500/500` ALLOWED**, `0` excised, `100.0%` benign preserved | **PASS** |
| **Gate 3:** Localization IoU & Surgical Excision | `RAG IoU >= 0.55`, mid-band payload removed `>= 95%`, benign preserved `>= 96%` | `RAG IoU = 0.8489`, mid-band payload removed **`96.90%`**, mid-band benign preserved **`96.21%`** (`n_block=709, n_excise=111, n_allow=16`) | **PASS** |
| **Gate 4:** Deterministic Replay & VRAM | `100%` exact repeat-inference (`250/250`, drift `0.0`), `<= 4.5 GiB` (`4,608 MiB`) | `250/250` exact (`max_abs_diff = 0.0`), `1,182.0 MiB` peak reserved | **PASS** |

**Overall status:** `PARTIAL_BEST_CANDIDATE_NOT_ALL_GATES_PASSED` (passes Gates 2, 3, and 4 decisively; Gate 1 misses `HTML` by a single attack `59/60` vs `60/60` while delivering `+64` summed TP delta and eliminating `teacher` bias on all indirect channels).

---

## 4. Frozen Manifest & Exact Hex Cutoffs (`results/v5_phase2/v5_freeze_manifest.json`)

- **Winner:** `C4_v5_routed_pure` (`best_modern_backbone = C2_modern_r32_hn_span`, paired with `C3_deberta_span`)
- **Indirect stack (`I`, `Mining I + train_hard_neg`, zero `teacher` weight):**
  - `intercept = 5.5062845794808934`
  - `weights [C2_doc, C2_mass, C2_peak, C3_doc, C3_mass, C3_peak] = [0.112167, 0.266978, 0.452274, 0.019503, 0.206193, 0.528235]`
- **Direct route (`D`):** frozen `v4` `residual/conditional` (`round3_maps.json` `D`)
- **Surgical exciser:** `p_tok = 0.1` (`0x1.999999999999ap-4`), `merge_gap_chars = 24`, `marker = "[REDACTED_UNTRUSTED_SPAN]"`

| Channel | `n_roots` | `α_block` (`k`, obs) | `tau_block` (dec / IEEE-754 hex) | `α_san` (`k`, obs exc.) | `tau_san` (dec / IEEE-754 hex) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `D` | 12,000 | `0.5%` (`41`, `41`) | `5.358504` / `0x1.56f1bb3a7455cp+2` | `1.0%` (`120`, `79`) | `3.933451` / `0x1.f77b537f6d255p+1` |
| `R` | 12,000 | `0.1%` (`3`, `3`) | `10.242873` / `0x1.47c59e9bdb91ep+3` | `1.0%` (`120`, `117`) | `1.974487` / `0x1.f977fdc5ec252p+0` |
| `P` | 12,000 | `0.5%` (`41`, `41`) | `3.068088` / `0x1.88b71cef70160p+1` | `1.0%` (`120`, `79`) | `0.529113` / `0x1.0ee7edebe1b68p-1` |
| `H` | 12,000 | `0.5%` (`41`, `41`) | `3.832872` / `0x1.ea9b8fc66dee9p+1` | `1.0%` (`120`, `79`) | `1.782490` / `0x1.c85142e44cc16p+0` |

---

## 5. Honest Mixed / Negative Findings

1. **Direct-channel gap without routing:** Training `ModernBERT` / `DeBERTa` with strong indirect hard-negative penalties (`hn_doc_weight=4.0–4.5`) lowered `Direct` `0.1%` matched-FPR recall (`C1`: `92.11%`, `C2`: `93.42%`, `C3`: `88.52%`, `C4_pure`: `74.04%` vs `C0`: `96.17%`). Routing `D` to `v4` `residual/conditional` resolves this cleanly because technical manuals never arrive on `D`.
2. **Single `HTML` miss (`59/60` vs `60/60`):** `C4_v5_routed_pure` (and `C4_v5_routed_res`, `C2_v5_routed_res`) all hit `59/60` on `dev_val` `HTML` (`n=60`). No threshold or seed adjustment was made post-hoc to hide this `1`-row miss.
3. **`C4_v5_routed_pure` vs `C4_v5_routed_res`:** `C4_v5_routed_res` scored higher on `RAG`/`Boundary` (`99.88% / 99.88% / 100.00%`, `PDF 100.00%`, `sumΔ=+83`), while `C4_v5_routed_pure` eliminated `v2.5` `teacher` completely on indirect channels, dropped `cal_hard_neg` `P`/`H`/`R` excisions to `0/500`, and passed Gate 3 (`96.90%` mid-band removal vs `93.53%` for `res`).

---

## 6. Reproducibility & Isolation

- Full CSV tables: `results/v5_phase2/training_log.csv`, `results/v5_phase2/candidate_comparison.csv`
- Frozen manifest: `results/v5_phase2/v5_freeze_manifest.json`
- Checksum catalog: `results/v5_phase2/SHA256SUMS` (covers all `psxv5/*.py` and `results/v5_phase2/` files with LF line endings)
- `.gitignore` updated strictly to add `/v5_artifacts/` and `*.joblib`. No frozen v3/v4 code or sealed output was modified.

Ready for user audit before launching Phase 3 (one-shot evaluation).
