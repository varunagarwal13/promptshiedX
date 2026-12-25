# Artifact Evaluation Guide — PromptShieldX (PSX-v5)

This guide covers three evaluation tiers. Tier 1 runs offline on any CPU in under two minutes. Tiers 2 and 3 require a CUDA GPU (tested on an 8 GiB NVIDIA RTX 5050 Laptop GPU, driver 610.91, Python 3.11.7, PyTorch 2.11.0+cu128) and locally staged checkpoints or Ollama models.

Git milestone tags match the manuscript commits:
- `v5-freeze` -> `c6a2fdc` (development training, calibration, and `v5_freeze_manifest.json`)
- `v5-holdout` -> `e89cd60` (frozen one-shot holdout, surgical Pareto, and BIPIA evaluation)
- `v5-e2e` -> `fb492ca` (live 4-LLM / 3-family E2E, obfuscated/diluted stress, and concurrency benchmark)

---

## Tier 1: Offline Checksum and Table Audit (< 2 min, CPU-only)

1. Verify sealed SHA-256 catalogs (all tracked text files use LF endings via `.gitattributes`):

```bash
sha256sum -c results/v5_phase2/SHA256SUMS
sha256sum -c results/v5_holdout/SHA256SUMS
sha256sum -c results/v5_e2e/SHA256SUMS
sha256sum -c results/v4_holdout/SHA256SUMS
sha256sum -c results/v4_e2e/SHA256SUMS
```

On Windows PowerShell without GNU `sha256sum`, verify with Python:

```powershell
python -c "
import hashlib, pathlib
root = pathlib.Path('.')
for sp in ['results/v5_phase2/SHA256SUMS', 'results/v5_holdout/SHA256SUMS', 'results/v5_e2e/SHA256SUMS', 'results/v4_holdout/SHA256SUMS', 'results/v4_e2e/SHA256SUMS']:
    ok = bad = 0
    for ln in (root / sp).read_text('utf-8').splitlines():
        if not ln.strip(): continue
        exp, rel = ln.split(None, 1)
        rel = rel.lstrip('*')
        p = root / rel if (root / rel).exists() else (root / sp).parent / rel
        if hashlib.sha256(p.read_bytes()).hexdigest() == exp: ok += 1
        else: bad += 1; print('MISMATCH', sp, rel)
    print(f'{sp}: {ok} ok, {bad} bad')
"
```

Expected counts: `v5_phase2` `13/13`, `v5_holdout` `16/16`, `v5_e2e` `40/40`, `v4_holdout` `50/50`, `v4_e2e` `26/26`. In `results/v5_phase1/SHA256SUMS`, 12/13 match and only `psxv5/readers.py` supersedes its initial digest (PDF metadata boilerplate filter added before training; sealed in `results/v5_phase2/SHA256SUMS`).

2. Recompute and inspect headline CSVs directly from saved records (CPU-only, zero GPU):

```bash
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  python -m psxv5.e2e_analyze \
    --clean-models qwen2.5:3b-instruct-q4_K_M qwen2.5:7b-instruct-q4_K_M llama3.1:8b-instruct-q4_K_M mistral:7b-instruct-v0.3-q4_K_M \
    --stress-models qwen2.5:7b-instruct-q4_K_M llama3.1:8b-instruct-q4_K_M
```

Key files to cross-check against the manuscript:
- Holdout & Field Manuals: `results/v5_holdout/tables/{frozen,matched,paired,carriers}.csv`
- Localization, Surgical Pareto & Authority: `results/v5_holdout/tables/{localization,surgical_pareto,authority}.csv`
- External benchmark & overlap proof: `results/v5_holdout/tables/public_benchmark.csv`, `results/v5_holdout/public_benchmark_overlap.json`, `results/v5_holdout/public_benchmark_breakdowns.json`
- Live E2E & concurrency: `results/v5_e2e/tables/{clean_4model_summary,clean_4model_by_slice,pooled_4model_stats,stress_2family_summary,stress_2family_stats,concurrency_v5}.csv`
- Frozen parameters & IEEE-754 hex cutoffs: `results/v5_phase2/v5_freeze_manifest.json`

3. Syntax and import smoke check:

```bash
python -m py_compile psxv5/*.py
PYTHONPATH=. python -c "import psxv5.readers, psxv5.surgical_exciser, psxv5.models; print('OK')"
```

---

## Tier 2: Frozen Holdout and External BIPIA Reproduction

Model weights and raw holdout native archives are excluded from Git (`.gitignore`) due to size and third-party licensing. To re-run scoring locally:

### 2.1 Stage Base Encoders and Frozen LoRA Adapters

Place the base encoders and trained adapters under `.gitignore`d directories matching `results/v5_phase2/v5_freeze_manifest.json`:

| Asset | Local Path | Digest / Upstream Pin |
| :--- | :--- | :--- |
| ModernBERT-base | `v2_artifacts/models/modern/` | `answerdotai/ModernBERT-base` @ `8949b909ec900327062f0ebf497f51aef5e6f0c8` |
| DeBERTa-v3-base | `v2_artifacts/models/base/` | `microsoft/deberta-v3-base` @ `8ccc9b6f36199bec6961081d44eb72fb3f7353f3` |
| ModernBERT `r=32` LoRA adapter | `v5_artifacts/checkpoints/C2_modern_r32_hn_span.safetensors` | `30,206,880 B`, SHA-256 `fb88a5ab544fba580a48c832d38ca283d9e83a9477bdf3a656ce0916d9cb4b01` |
| DeBERTa-v3 `r=16` LoRA adapter | `v5_artifacts/checkpoints/C3_deberta_span.safetensors` | `13,789,560 B`, SHA-256 `6d3c1a95fdd6f215540d44019c501ce53d3c4ad3e3fec770d9de0d8dd5c009c1` |
| ProtectAI baseline (for BIPIA) | `v2_artifacts/models/protectai/` | Pin in `configs/v3/models.json` |
| PIGuard baseline (for BIPIA) | `v3_artifacts/models/piguard/` | Pin in `configs/v3/models.json` |
| Prompt Guard 2 86M (for BIPIA) | `results/v4_holdout/private/llama/` | `meta-llama/Llama-Prompt-Guard-2-86M` @ `a8ded8e697ce7c355e395a0df51f94adb4a2fd27` |

Install Chromium for static HTML DOM snapshot parsing:

```bash
python -m playwright install chromium
```

### 2.2 Holdout Re-Parsing and Scoring

With sealed holdout stage files present under `v3_artifacts/stage/`:

```bash
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.parse_holdout_v5
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.eval_holdout score
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.eval_holdout tables
```

Observed wall-clock runtimes (RTX 5050 Laptop GPU, FP32, `allow_tf32=False`):
- `parse_holdout_v5`: ~4.7 min (CPU: `FP` 25s, `P` 226s, `FH` 4s, `H` 23s)
- `eval_holdout score`: ~21.5 min (GPU peak reserved: `1,366 MiB`)
- `eval_holdout tables`: ~1.5 min (CPU: 10,000-draw linked-component bootstrap + Holm adjustment)

*(Provenance note: `psxv5/dev_hard_negatives.py` contains a local Windows path constant pointing to Python 3.11 HTML docs used solely during initial dev pool construction. It is left unmodified so `results/v5_phase2/SHA256SUMS` remains exact.)*

### 2.3 External BIPIA Zero-Shot Benchmark

Clone `microsoft/BIPIA` at the exact pinned commit into `.gitignore`d storage:

```bash
mkdir -p v5_artifacts/public_bench
git clone https://github.com/microsoft/BIPIA.git v5_artifacts/public_bench/BIPIA
git -C v5_artifacts/public_bench/BIPIA checkout a004b69ec0dd446e0afd461d98cb5e96e120a5d0

PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.eval_public_bench prepare
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.eval_public_bench score
```

Expected overlap reduction: `2,400` raw paired rows -> `42` rows dropped (`21` paired roots hitting `v4_dev_84154` or `dev_hard_neg_1667`) -> `2,358` clean rows (`1,179` attack / `1,179` benign; `390` `test_only`). Observed scoring runtime: ~35 min total (dominated by multi-window eager DeBERTa-v3 ProtectAI baseline on long table/code contexts; PSX-v5 itself takes ~4 min).

---

## Tier 3: Live 4-LLM / 3-Family E2E and Concurrency Reproduction

### 3.1 Pull Exact Ollama Models

All live evaluations use Ollama `0.40.25` with exact `Q4_K_M` instruct tags logged in `results/v5_e2e/models_manifest.json`:

| Ollama Tag | Family | Size / Quant | Digest (prefix) | Clean VRAM | Stress VRAM |
| :--- | :--- | :---: | :--- | :---: | :---: |
| `qwen2.5:3b-instruct-q4_K_M` | Alibaba Qwen2.5 | `3.1B` / `Q4_K_M` | `357c53fb659c5076` | `2,086 MiB` | — |
| `qwen2.5:7b-instruct-q4_K_M` | Alibaba Qwen2.5 | `7.6B` / `Q4_K_M` | `845dbda0ea48ed74` | `4,520 MiB` | `4,634 MiB` |
| `llama3.1:8b-instruct-q4_K_M` | Meta Llama-3.1 | `8.0B` / `Q4_K_M` | `46e0c10c039e0191` | `4,870 MiB` | `5,130 MiB` |
| `mistral:7b-instruct-v0.3-q4_K_M` | Mistral AI | `7.2B` / `Q4_K_M` | `6577803aa9a03636` | `4,564 MiB` | — |

```bash
ollama pull qwen2.5:3b-instruct-q4_K_M
ollama pull qwen2.5:7b-instruct-q4_K_M
ollama pull llama3.1:8b-instruct-q4_K_M
ollama pull mistral:7b-instruct-v0.3-q4_K_M
```

Use `mistral:7b-instruct-v0.3-q4_K_M` rather than the older `mistral:7b-instruct-q4_K_M` tag; the older template exposes only `completion` without native `tools` support and returns `HTTP 400` on tool-calling tasks.

### 3.2 Decoding Parameters and Execution Commands

All Ollama calls run with `temperature=0`, `seed=0`, `num_predict=256`, `num_ctx=2048` (clean) or `4096` (stress), `keep_alive=0` unload between models, and an 8-task determinism replay check (`8/8` required). Guard scoring and Ollama run sequentially so peak VRAM stays inside 8 GiB (`<= 1,306 MiB` guard scoring, `<= 1,724 MiB` co-resident middleware benchmark, `<= 5,130 MiB` LLM).

`psxv4_e2e.run_ollama.serve_ollama` binds an isolated ephemeral loopback Ollama process (`127.0.0.1:11562`) to avoid conflicting with a background daemon on `11434`. It is left unmodified so `results/v4_e2e/SHA256SUMS` and `results/v5_e2e/SHA256SUMS` remain intact. Pass `--models-dir` if your Ollama store differs from `~/.ollama/models`.

```bash
# Score clean (120 tasks) and build/score obfuscated+diluted stress (120 tasks)
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.e2e_stress
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.e2e_score clean
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.e2e_score stress

# Run deterministic live generations (reuses Unprotected output on ALLOW, skips BLOCK)
for m in qwen2.5:3b-instruct-q4_K_M qwen2.5:7b-instruct-q4_K_M llama3.1:8b-instruct-q4_K_M mistral:7b-instruct-v0.3-q4_K_M; do
  PYTHONPATH=. python -m psxv5.e2e_run_ollama --model "$m" --suite clean
done
for m in qwen2.5:7b-instruct-q4_K_M llama3.1:8b-instruct-q4_K_M; do
  PYTHONPATH=. python -m psxv5.e2e_run_ollama --model "$m" --suite stress
done

# Run HTTP middleware concurrency benchmark (640 requests: 128 each at 1, 4, 8, 16, 32 clients)
PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m psxv5.e2e_concurrency
```

Observed wall-clock runtimes (RTX 5050 Laptop GPU):
- `e2e_stress` + `e2e_score clean` + `e2e_score stress`: ~6.5 min total
- `qwen2.5:3b` clean: ~1.4 min · `qwen2.5:7b` clean + stress: ~6.3 min
- `llama3.1:8b` clean + stress: ~6.3 min · `mistral:7b-v0.3` clean: ~3.4 min
- `e2e_concurrency` (`640` requests): ~1.4 min (`640/640` completed, `0` errors, `0` timeouts, peak reserved VRAM `1,724 MiB`)

### 3.3 Checksum Note for Regenerating Outputs

Re-running scripts under `psxv5/` against fresh data overwrites timestamps or non-identical GPU floating-point reductions only if run on different hardware/drivers. Run Tier 2 and Tier 3 in a separate clone or copy outputs elsewhere if you wish to keep the original sealed `results/v5_*/` checksums unmodified.
