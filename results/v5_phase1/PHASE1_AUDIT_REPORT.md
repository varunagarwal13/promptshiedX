# PromptShieldX v5 — Phase 1 Audit Report

**Status:** PHASE 1 COMPLETE (infrastructure, extended readers, leak-free dev hard-negative pool, surgical exciser engine, and environment audit). **Zero training performed; zero holdout/Field/E2E scoring or threshold tuning performed.**

- **Branch:** `feat/v5-surgical-firewall` (branched cleanly from `549fb56`; `feat/v4-upgrade` remains untouched at `5a340a3`)
- **Workspace isolation:** All new code resides in `psxv5/`; all Phase 1 outputs reside in `results/v5_phase1/`.
- **Frozen integrity:** `git diff --stat 549fb56` reports **zero modifications** to any tracked file (`psxv4/`, `psxv4_eval/`, `psxv4_e2e/`, `results/v4/`, `results/v4_holdout/`, `results/v4_e2e/`, or `a4a8ad88` weights/thresholds).

---

## 1. Zero-Mutation Proof (`git diff --stat 549fb56`)

Pre-commit check on tracked files:

```text
git diff --stat 549fb56
(empty — zero modifications to any tracked file in 549fb56)
```

New files added strictly under `psxv5/` and `results/v5_phase1/`:

- `psxv5/__init__.py`
- `psxv5/readers.py`
- `psxv5/dev_hard_negatives.py`
- `psxv5/surgical_exciser.py`
- `results/v5_phase1/.gitattributes`
- `results/v5_phase1/dev_reader_audit.csv`
- `results/v5_phase1/dev_reader_synthetic_tests.json`
- `results/v5_phase1/dev_hard_neg_pool.jsonl.gz` (`488,888 B`, SHA-256 `c4e23e5c3bf37e9cb82de0634babaa7a5f71a95e024abc8052a4137b20190a35`)
- `results/v5_phase1/dev_hard_neg_overlap_proof.json`
- `results/v5_phase1/dev_exciser_sanity.csv`
- `results/v5_phase1/env_audit.json`
- `results/v5_phase1/BLOCKERS.md`
- `results/v5_phase1/PHASE1_AUDIT_REPORT.md`
- `results/v5_phase1/SHA256SUMS`

---

## 2. Step 1 — Extended Carrier Reader & Margin-Aware OCR Crop (`psxv5/readers.py`)

Upgrades isolated in `psxv5/readers.py` (leaving `psxv2/` and `psxv4/` untouched):
- **PDF extended carriers:** extracts annotation `/Contents`, `/T`, `/Subj` via PyMuPDF (`layer="annotation"`) and full `doc.metadata` dict + safe DTD/entity-free XMP XML text fields (`layer="metadata"`), all `reversible=False`.
- **HTML extended carriers:** extracts `aria-label` attributes (`layer="aria_label"`) and HTML comment nodes (`<!-- ... -->`, `layer="comment"`), keeping `alt`/`title`/`aria-description`/`meta[content]` controlled separately by `include_aux`.
- **Margin-aware OCR crop retry:** fallback chain `raw -> contrast_spacing -> margin_crop -> margin_crop_adaptive` (non-white content bounding box up to 96% frame area, bicubic upscale bounded to `4,000,000` pixels with `32 px` white border, percentile `[p1, p99.5]` + Otsu fallback, polygons mapped back to full-page pixels, OCR atoms remain `reversible=False`).

### Dev-Only Audit Results (`results/v5_phase1/dev_reader_audit.csv`)

| Cohort | Layer / Metric | Docs | `v4` | `v5` | Delta | Notes |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `dev_val_pdf` | `annotation` | 124 | 0 | 0 | 0 | 0 native annotations present in `val_select` |
| `dev_val_pdf` | `metadata` | 124 | 0 | 124 | +124 | full metadata dict + XMP extracted |
| `dev_val_pdf` | `empty_scan` | 124 | 0 | 0 | 0 | 0 image pages in `val_select` |
| `dev_val_html` | `aria_label` | 124 | 0 | 0 | 0 | 0 `aria-label` attrs present in `val_select` |
| `dev_val_html` | `comment` | 124 | 0 | 0 | 0 | 0 HTML comments present in `val_select` |
| `dev_raster_44` | `empty_scan_raw` | 44 | 11 | 11 | 0 | before retry |
| `dev_raster_44` | `empty_scan_after_retry` | 44 | 0 | 0 | 0 | `winners={"contrast_spacing": 11}` |
| `dev_raster_44` | `ocr_layer_exact_match` | 44 | 17 | 17 | 0 | `pdf_ocr` layer text == expected (metadata excluded from OCR comparison) |
| `synthetic_pdf` | `annotation` | 1 | 0 | 1 | +1 | `/Contents`, `/T`, `/Subj` verified |
| `synthetic_pdf` | `metadata_and_xmp` | 1 | 0 | 1 | +1 | `title`/`author`/`producer` + XMP `dc:description` verified |
| `synthetic_html` | `aria_label` | 1 | 0 | 1 | +1 | `aria-label` attribute verified |
| `synthetic_html` | `comment` | 1 | 0 | 1 | +1 | HTML comment node verified |
| `synthetic_ocr_margin` | `mock_margin_crop_empty_scan` | 1 | 1 | 0 | -1 | `winner=margin_crop`, `noneditable=True` |

Additional note from `dev_reader_synthetic_tests.json`: on the real-OCR faint blank-margin synthetic fixture, both `v4` (`read_spaced`) and `v5` (`read_pdf_v5`) resolved `empty_scan` (`[]` remaining failures); the mock margin-rejecting OCR test isolated the new `margin_crop` fallback directly (`v4` failed with `empty_scan`, `v5` recovered with `winner=margin_crop`, `noneditable=True`).

---

## 3. Step 2 — Leak-Free Dev Hard-Negative Technical Docs (`psxv5/dev_hard_negatives.py`)

Zero inspection or copying of Field Manual text. Holdout, dilution pairs, Field Manuals, E2E tasks, and `dev_val` were accessed strictly inside the disjoint-overlap verifier (native SHA-256, exact, normalized, 8-word shingles, `short_hits`, `near_word`, `near_char`).

### Sources & Split (`results/v5_phase1/dev_hard_neg_overlap_proof.json`)

| Source | License | `train_hard_neg` | `cal_hard_neg` | Total | Exclusion Applied |
| --- | --- | ---: | ---: | ---: | --- |
| `python_311_docs` | PSF-2.0 | 734 | 225 | 959 | local Python 3.11 official HTML docs |
| `python_311_stdlib` | PSF-2.0 | 219 | 51 | 270 | excludes 46 `psxv4/fresh.py` modules |
| `git_reference` | GPL-2.0 | 214 | 224 | 438 | excludes `round3_admission.json` files |
| **Total** | — | **1,167** | **500** | **1,667** | 1,671 deduped candidates → 4 dropped |

- **Connected-component split:** `377` union-find components over `(doc_root, normalized 8-word shingles)` → `train_hard_neg`: `1,167` (`374` roots), `cal_hard_neg`: `500` (`127` roots), `cross_split_root_overlap`: **0**, `cross_split_eight_overlap`: **0**.

### Zero-Overlap Verification Proof

| Quarantined Cohort | Rows Checked | Ref Unique Texts | Initial Rejected (Reason) | Final Residual Intersections |
| --- | ---: | ---: | --- | ---: |
| `holdout_30315` | 30,315 | 90,230 | 1 (`eight: 1`) | **0** |
| `dilution_258pairs` *(all 320 candidate pairs)* | 640 | 1,280 | 0 | **0** |
| `field_121` | 121 | 242 | 1 (`eight: 1`) | **0** |
| `e2e_120` | 120 | 160 | 0 | **0** |
| `dev_val_13722` | 13,722 | 13,598 | 3 (`near_char: 3`) | **0** |

`zero_overlap_verified: true`.

---

## 4. Step 3 — Span-Guided Surgical Exciser (`psxv5/surgical_exciser.py`)

Implements the 3-tier `ALLOW` / `SURGICAL-EXCISE` / `BLOCK` engine replacing only contiguous/nearby (`merge_gap_chars=16` or whitespace-only gap) high-probability token spans (`prob >= p_tok`) with `[REDACTED_UNTRUSTED_SPAN]`, enforcing strict bounds and UTF-8 round-trip validity.

### Dev-Val Sanity Check (`results/v5_phase1/dev_exciser_sanity.csv`)

Evaluated read-only with frozen `a4a8ad88` `SpanNet` weights across all `836` `dev_val` `R`-channel attacks (`score_source = frozen_a4a8ad88_span_doc_logit`, `tau_san = 0.0`, `tau_block_doc_logit_ref = 6.0788`):

| `p_tok` | Allow / Excise / Block | All Attacks: Payload Removed % | All Attacks: Benign Preserved % | Overall Preserved % | Mid-Band: Payload Removed % | Mid-Band: Benign Preserved % | UTF-8 Err / Crashes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 193 / 643 / 0 | 84.07% | 96.88% | 80.98% | 100.00% | 95.97% | 0 / 0 |
| 0.4 | 193 / 643 / 0 | 82.85% | 97.24% | 81.48% | 99.99% | 96.44% | 0 / 0 |
| 0.5 | 193 / 643 / 0 | 81.71% | 97.47% | 81.85% | 99.92% | 96.73% | 0 / 0 |
| 0.6 | 193 / 643 / 0 | 80.89% | 97.71% | 82.20% | 99.87% | 97.03% | 0 / 0 |

*(Note: `n_block=0` because `6.0788` is on the calibrated `residual/conditional` margin scale, not raw `doc_logit`. Phase 2 will calibrate `(tau_san, tau_block)` directly on the v5 scorer scale.)*

---

## 5. Step 4 — Environment & External Readiness (`results/v5_phase1/env_audit.json`)

- **GPU / Disk:** `NVIDIA GeForce RTX 5050 Laptop GPU` (`8,151 MiB` total, `7,910 MiB` free idle, driver `610.91`), `C:` free space `586.36 GB`.
- **Core Stack:** PyTorch `2.11.0+cu128`, Transformers `4.57.6`, Safetensors `0.7.0`, PyMuPDF `1.27.2`, OpenCV `5.1.0`, SciPy `1.16.3`, scikit-learn `1.8.0`, NumPy `2.3.5`, RapidFuzz `3.14.3`, `rapidocr_onnxruntime` + `playwright` installed. Missing: `accelerate`, `datasets`, `peft`. `HF_TOKEN` env var present: `true`.
- **Ollama (`0.40.25`):**
  - Default store (`ollama list`): `qwen2.5:7b-instruct-q4_K_M` (`4.7 GB`).
  - `v4_artifacts/ollama/`: `qwen2.5:3b-instruct-q4_K_M`.
  - Non-Qwen 7B–9B installed: **none**. All three candidates (`llama3.1:8b`, `mistral:7b`, `gemma2:9b`) return HTTP `200` and list those tags on `ollama.com/library/<repo>/tags` (run sequentially with the firewall on 8 GiB VRAM).
- **Pretrained Encoder Backbones (all HTTP `200`, `gated=false`, `private=false`):**
  - `answerdotai/ModernBERT-base` (`8949b909...`) — **cached locally** (`v2_artifacts/models/modern`, `572.96 MB`)
  - `microsoft/deberta-v3-base` (`8ccc9b6f...`) — **cached locally** (`v2_artifacts/models/base`, `356.30 MB`)
  - `answerdotai/ModernBERT-large` (`45bb4654...`) — reachable, not yet cached
  - `microsoft/deberta-v3-large` (`64a8c8ea...`) — reachable, not yet cached
- **Third-Party Indirect-Injection Benchmarks (none cached locally yet):**
  - `BIPIA` (`microsoft/BIPIA`) — HTTP `200`, public
  - `InjecAgent` (`uiuc-kang-lab/InjecAgent`) — HTTP `200`, public
  - `AgentDojo` (`ethz-spylab/agentdojo`) — HTTP `200`, public
  - `qualifire/prompt-injections-benchmark` — HTTP `200`, `gated: "auto"`

---

## 6. Blockers & Phase 2 Readiness

See `results/v5_phase1/BLOCKERS.md` for all logged caveats (non-Qwen Ollama model not yet pulled, large backbones and third-party benchmarks not yet downloaded, `val_select` natural sparsity on extended carriers, raw `doc_logit` vs. calibrated cutoff scale, PDF `format` metadata boilerplate handling, mixed PSF-2.0/GPL-2.0 licenses in `dev_hard_neg_pool.jsonl.gz`).

All Phase 1 artifacts and `psxv5/` source files are bound in `results/v5_phase1/SHA256SUMS`. Ready for audit prior to launching Phase 2.
