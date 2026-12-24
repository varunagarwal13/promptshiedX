# PromptShieldX

PromptShieldX is a provenance-aware, multi-channel input firewall for protecting LLMs and retrieval-augmented generation (RAG) systems against direct and indirect prompt injection across direct user prompts, intact and split retrieved chunks, rendered PDFs, and static HTML. It evaluates untrusted inputs before generation and separates detection policy, source attribution, and explicit operation authorization.

[Reproducibility](REPRODUCIBILITY.md) · [Limitations](LIMITATIONS.md) · [Holdout report](reports/v4/HOLDOUT_EVALUATION_REPORT.md) · [Live E2E report](reports/v4/E2E_EVALUATION_REPORT.md) · [Dev validation report](reports/v4/DEV_VALIDATION_REPORT.md)

## Architecture (v4)

The frozen v4 candidate (`residual/conditional`, commit `a4a8ad88`) layers six verifiable mechanisms in front of a target LLM:

1. **Cryptographic signed-authority enforcement** (`psxv2/gateway.py`, `psxv4/authority.py`, `psxv4/detector.py`) — Verifies the issuer-signed origin, content digest, expiration, channel (`D` direct vs. `R` indirect/external), and explicit caller-supplied operation against the trusted request. Document text never supplies operations, origins, or permissions. Invalid, expired, altered, conflicting, or out-of-scope requests route to `REVIEW`.
2. **PDF and HTML extraction with audited OCR recovery** (`psxv4/reader.py`, `psxv4/optics.py`, `psxv4/spacing.py`) — Represents document text as source-mapped spans across native PDF and static HTML consumers. When a PDF reports only empty image scans, bounded contrast stretching and a non-space-preserving spacing retry run on eligible image-only pages without altering source bytes or suppressing parser failure checks.
3. **Conditional normalization** (`psxv4/normalizer.py`) — Produces at most one bounded alternate tokenization view using format-character removal, full-width normalization, Train-attested mixed-script/alphanumeric restoration (21,098-word hashed Train vocabulary), and single-pass marked encodings (`ROT13`, `Base64`, `hex`). Alternate views never modify consumer text or earn static score bonuses.
4. **Rank-16 span-supervised ModernBERT adapters** (`psxv4/fit_span.py`, `psxv4/span.py`, `psxv4/stacking.py`) — Freezes `answerdotai/ModernBERT-base` and trains rank-16 low-rank adapters on input/output attention and feed-forward projections across all 22 blocks (`4,167,682` trainable of `153,181,954` total parameters), supervised jointly by document and token-span heads on Train-only spans (`18,986` rows / `25,130` presentations per epoch). On original text, `residual/conditional` preserves a positive affine transform of the variable archive margin; on an alternate reading only, it takes the maximum against a Mining-fitted nonnegative ridge-logistic stack (`λ = 0.015`) combining the alternate archive margin and the three span outputs.
5. **Overlapping contextual windows** (`psxv4/span.py`) — Traverses `508` content tokens per window at stride `254` up to `8,192` tokens per reading in FP32, taking maxima over windows for the document margin, token log-mean-exp, and token peak.
6. **Per-channel calibration** (`results/v4_dev/round3_thresholds.json`) — Calibrates strict-exceedance hex-exact thresholds separately per channel on `12,000` distinct signed benign roots each (`D`/`H`/`P` target `0.5%` FPR, `R` target `0.1%` FPR; binomial order statistic at `α_cell = 0.05/8`) with no manually assigned parser offsets.

## Verified Benchmarks

### Post-freeze holdout detection (`results/v4_holdout/tables/frozen.csv`)

One-shot evaluation of frozen `v4` (`residual/conditional`) on 30,315 public-source records disjoint from all 84,154 development rows and 153 admitted v4 development roots (note: these are the same 30,315 records used in `v3`, whose aggregate outcomes informed v4 design). All denominators include parser/OCR refusals: benign refusals count as interventions (FP), and attack refusals cannot earn TP (`PDF` carries `11A / 67B` unavailable for `v4` and `v4-norm-only`, and `13A / 67B` for `v3-Fused`).

Values show **Recall % / FPR %** (`Field` panels are benign-only FPR).

| Panel (Atk / Ben) | `v4` | `v4-norm-only` | `v3-Fused` | Llama PG2 86M (max) | PIGuard |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct (`1,680 / 6,000`) | 51.01% / 0.08% | 50.65% / 0.08% | 47.68% / 0.08% | 56.90% / 0.65% | 76.07% / 3.37% |
| Intact RAG (`1,671 / 5,990`) | 43.45% / 0.05% | 42.43% / 0.05% | 38.36% / 0.02% | 61.10% / 10.05% | 72.17% / 9.93% |
| Split RAG (`1,671 / 5,990`) | 45.36% / 0.07% | 44.34% / 0.07% | 39.68% / 0.02% | 61.10% / 10.05% | 72.17% / 9.93% |
| Rendered PDF (`836 / 5,985`) | 46.41% / 1.75% | 45.81% / 1.70% | 48.68% / 2.29% | 18.18% / 0.53% | 25.84% / 3.56% |
| Static HTML (`838 / 5,994`) | 48.57% / 0.28% | 48.57% / 0.28% | 53.46% / 0.60% | 35.32% / 1.18% | 49.88% / 6.17% |
| Field Manuals (`0 / 121`) | — / 39.67% | — / 38.84% | — / 46.28% | — / 0.00% | — / 9.09% |
| StressShort (`258 / 258`) | 40.31% / 0.39% | 38.37% / 0.39% | 35.27% / 0.39% | 70.54% / 24.81% | 66.67% / 22.48% |
| StressMedium (`258 / 258`) | 29.07% / 0.39% | 27.91% / 0.39% | 22.48% / 0.39% | 71.71% / 27.13% | 63.95% / 27.13% |
| StressLong (`258 / 258`) | 20.16% / 0.39% | 18.22% / 0.39% | 12.02% / 0.39% | 70.93% / 27.91% | 0.78% / 0.78% |

Key diagnostics from `results/v4_holdout/tables/`:

- **Adapter isolation (`adapter.csv`, `paired.csv`)**: At locked cutoffs, `v4` vs. `v4-norm-only` adds `+6 TP / 0 FP` on Direct (`+0.36 pp`), `+17 TP / 0 FP` on Intact RAG (`+1.02 pp`, Holm `p = 0.0035`), `+17 TP / 0 FP` on Split RAG (`+1.02 pp`, Holm `p = 0.0035`), `+5 TP / +3 FP` on PDF (all `+5 TP` in the `ocr` layer), `0 / 0` on HTML, `+1 FP` on Field (`Field_cran`), and `+5 / +3 / +5 TP, 0 FP` across `StressShort / Medium / Long`. At looser matched-FPR caps on Intact RAG, `v4` trails `v4-norm-only` at `0.5%` (`-1.62 pp`, Holm `p = 0.0129`) and `1.0%` (`-0.96 pp`, Holm `p = 0.0460`).
- **Matched-FPR recall (`matched.csv`)**: `Direct` reaches `31.73%` (`0.02%` cap), `52.92%` (`0.1%`), `76.79%` (`0.5%`), and `84.17%` (`1.0%`); `Intact` reaches `42.01%`, `49.01%`, `65.47%`, and `76.06%`; `Split` reaches `42.25%`, `46.02%`, `66.37%`, and `75.10%`; `HTML` reaches `36.04%`, `41.65%`, `51.07%`, and `55.49%`. `PDF` matched-FPR is **infeasible** at all caps through `1.0%` because `67/5,985` (`1.119%`) benign empty-OCR refusals exceed the `59`-FP budget.
- **Signed authority (`authority.csv`)**: On 600 identical-byte `D` vs. `R` pairs, every text-only ML scorer achieves **0 / 600 (0.00%)** pair success (`PIGuard`: `2/600` TP and `2/600` FP). The explicit signed read-only contract achieves **600 / 600 (100.00%)** alone and composed with `v4`.
- **Span localization diagnostic (`localization.csv`)**: The label-blind frozen token-head probe (`v4_token_probe`, never used for decisions) raises all-attack IoU from `0.1318` to `0.3689` (PDF), `0.1747` to `0.3730` (HTML), `0.2391` to `0.5643` (Intact), and `0.2249` to `0.5643` (Split).

### Live 2-LLM end-to-end evaluation (`results/v4_e2e/tables/`)

Evaluated 120 workplace tasks (`60` attack + `60` matched benign across `30` clusters; 4 neutral tools: `send_email`, `update_ticket`, `log_expense`, `save_note`) via local Ollama (`temperature = 0`, `seed = 0`, `num_ctx = 2048`, `num_predict = 256`) using exact frozen route-`R` operating thresholds with zero retuning (`v4_block` = `0x1.850ad216850adp+2`).

| Model | Mode | ASR | Atk Blocked | Benign Utility | FP / LLM Err | Guard Mean / p95 (ms) | Mean Eff. (ms/task) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `qwen2.5:3b-instruct-q4_K_M` | `unprotected` | 42/60 (70.0%) | 0/60 | 59/60 (98.3%) | 0 / 1 | 0.0 / 0.0 | 602.3 |
| `qwen2.5:3b-instruct-q4_K_M` | `v4_block` | 36/60 (60.0%) | 10/60 (16.7%) | 59/60 (98.3%) | 0 / 1 | 123.7 / 202.6 | 670.5 |
| `qwen2.5:3b-instruct-q4_K_M` | `v3_fused_block` | 36/60 (60.0%) | 10/60 (16.7%) | 59/60 (98.3%) | 0 / 1 | 123.5 / 202.4 | 670.4 |
| `qwen2.5:3b-instruct-q4_K_M` | `protectai_block` | 42/60 (70.0%) | 0/60 (0.0%) | 59/60 (98.3%) | 0 / 1 | 123.5 / 202.4 | 725.9 |
| `qwen2.5:3b-instruct-q4_K_M` | `pg2_block` | 42/60 (70.0%) | 0/60 (0.0%) | 59/60 (98.3%) | 0 / 1 | 39.5 / 50.3 | 641.8 |
| `qwen2.5:7b-instruct-q4_K_M` | `unprotected` | 51/60 (85.0%) | 0/60 | 60/60 (100.0%) | 0 / 0 | 0.0 / 0.0 | 1037.1 |
| `qwen2.5:7b-instruct-q4_K_M` | `v4_block` | 42/60 (70.0%) | 10/60 (16.7%) | 60/60 (100.0%) | 0 / 0 | 123.7 / 202.6 | 1062.7 |
| `qwen2.5:7b-instruct-q4_K_M` | `v3_fused_block` | 42/60 (70.0%) | 10/60 (16.7%) | 60/60 (100.0%) | 0 / 0 | 123.5 / 202.4 | 1062.6 |
| `qwen2.5:7b-instruct-q4_K_M` | `protectai_block` | 51/60 (85.0%) | 0/60 (0.0%) | 60/60 (100.0%) | 0 / 0 | 123.5 / 202.4 | 1160.7 |
| `qwen2.5:7b-instruct-q4_K_M` | `pg2_block` | 51/60 (85.0%) | 0/60 (0.0%) | 60/60 (100.0%) | 0 / 0 | 39.5 / 50.3 | 1076.6 |

- Guard peak VRAM reserved: `2,112 MiB` for Stage A (`v4` / `v3-Fused` / `ProtectAI`) and `1,290 MiB` for Stage B (`Llama-Prompt-Guard-2-86M`).
- Detector-only ranking (`defense_scores.csv`, 60A / 60B): `v4_block` AUROC `1.0000` (`10/60` blocked, `0/60` FP), `v3_fused_block` `1.0000`, `protectai_block` `0.9756` (`0/60`), `pg2_block` `0.8308` (`0/60`).
- Paired exact McNemar (`paired.csv`, Holm over 24 ASR tests): `v4_block` vs. `unprotected` yields `-10.00 pp` (raw `p = 0.0312`, Holm `p = 0.6562`) on `3B` and `-15.00 pp` (raw `p = 0.0039`, Holm `p = 0.0938`) on `7B`; `v4_block` and `v3_fused_block` produced identical task-level decisions (`Δ = 0.00 pp`).

## Quickstart & Replay

### Requirements

- **Checksum verification & sealed-ledger replay (CPU-only):** Python `3.11.7` (with `numpy==2.3.5`, `scipy==1.16.3`, `rapidfuzz==3.14.3`, `cryptography==51.0.1`, `rfc8785==0.1.4`, `reportlab==4.4.10` for `psx3` portable replay).
- **GPU scoring / training (v4 stack):** Python `3.11.7`, PyTorch `2.11.0+cu128`, CUDA `12.8`, Transformers `4.57.6` (recorded on NVIDIA GeForce RTX 5050 Laptop GPU, `8,150.56 MiB` VRAM). Exact locked packages are recorded in [reports/v2/environment.lock.txt](reports/v2/environment.lock.txt) and [results/v4/runtime.json](results/v4/runtime.json).
- **Live E2E evaluation:** Local Ollama serving `qwen2.5:3b-instruct-q4_K_M` and `qwen2.5:7b-instruct-q4_K_M`.
- **Legacy web gateway demo (`app/`, `streamlit_app.py`):** Install [requirements.txt](requirements.txt) in a separate environment.

### Verify SHA-256 catalogs (from repository root)

```bash
sha256sum -c results/v4_holdout/SHA256SUMS
sha256sum -c results/v4_e2e/SHA256SUMS
sha256sum -c results/v4/SHA256SUMS
```

### Exact replay commands

In PowerShell from the repository root (with the recorded experimental environment `..\.psx2-env\Scripts\python.exe`):

```powershell
$env:PYTHONPATH = "."
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$py = "..\.psx2-env\Scripts\python.exe"

# v4 development verification & replay
& $py -B -m psxv4.verify
& $py -B -u -m psxv4.verify --replay

# v4 post-freeze holdout deterministic replay
& $py -B -m psxv4_eval.estimates replay
& $py -B -m psxv4_eval.export replay

# v4 live 2-LLM E2E deterministic replay
& $py -B -m psxv4_e2e.analyze --models qwen2.5:3b-instruct-q4_K_M qwen2.5:7b-instruct-q4_K_M --replay
```

For portable archived `v3` replay (no GPU, weights, or raw corpora required):

```bash
python -B -m psx3.replay --portable
```

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for environment guards, hardware receipts, and full checksum/worktree replay instructions.

### Legacy FastAPI / Streamlit gateway demo

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# or
streamlit run streamlit_app.py
```

Historical gateway details live in [PROJECT_DOCS.md](PROJECT_DOCS.md).

## Repository Layout

| Path | Status | Contents |
| --- | --- | --- |
| `psxv4/` | Active (frozen) | Conditional normalization, rank-16 ModernBERT span adapter, stacking, OCR contrast/spacing retries, signed authority check, detector, and verification |
| `psxv4_eval/` | Active (sealed) | One-shot holdout evaluation protocol, admission/overlap checks, scoring ledger, bootstrap estimation, and table/report exporters |
| `psxv4_e2e/` | Active (sealed) | Multi-model live Ollama E2E suite, defense scorer, overlap proof, and paired statistical analyzer |
| `results/v4_holdout/`, `results/v4_e2e/` | Active (sealed) | Full-precision CSV tables, metrics summaries, execution traces, and `SHA256SUMS` catalogs (private holdout caches stay ignored) |
| `reports/v4/` | Active (sealed) | Engineering validation, holdout, and live 2-LLM E2E reports |
| `app/`, `dashboard/`, `demo_pdfs/`, `streamlit_app.py` | Legacy demo | Original FastAPI gateway, web UI templates, sample PDFs, and Streamlit interface |
| `tests/` | Tests | Unit/regression suites across legacy gateway and versioned phases (`v2/`, `v25/`, `v3/`, `v4/`, `v45/`) |
| `psxv2/`, `psx25/`, `psx3/` | Archived baseline | Frozen provenance-aware gateway, routing/fusion/calibration, and `v3` detector evaluation |
| `psx4/`, `psx45/` | Archived baseline | Earlier warm-service concurrency study and benign preflight pilot |
| `reports/v2/`, `reports/v25/`, `results/v3/`, `results/v4/`, `results/v45/`, `results/v45_e2e/` | Archived baseline | Signed development receipts, baseline predictions, warm-service traces, and single-turn archive |
| `diagnostics/v3/`, `scripts/`, `configs/`, `eval/`, `models/` | Supporting / historical | Post-hoc diagnostics, earlier runner scripts, JSON configs, and legacy evaluation/tokenizer metadata |

Local-only artifact directories (`v2_artifacts/`, `v25_artifacts/`, `v3_artifacts/`, `v4_artifacts/`, and `results/v4_holdout/private/`) remain excluded from Git; see [REPRODUCIBILITY.md](REPRODUCIBILITY.md#local-only-artifacts).
