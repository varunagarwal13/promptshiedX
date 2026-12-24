# Reproducibility Guide

This guide documents exact verification, replay, checksum, and environment details for PromptShieldX v4 and the archived `v2`–`v4.5` baselines. Use a Git clone with history so commit-bound integrity checks can resolve frozen anchors.

## Verification Commands

| Goal | Command (from repository root unless noted) | Evidence checked |
| --- | --- | --- |
| v4 development integrity | `python -B -m psxv4.verify` | `results/v4_dev/SHA256SUMS` (98 files), adapter/lock digests |
| v4 development replay | `python -B -u -m psxv4.verify --replay` | Mining fits, locked calibration, clean panels, supplemental metrics, bootstrap, report bytes |
| v4 full dev rebuild (GPU) | `python -B -u -m psxv4.verify --full` | Signed admission, Train-only optimization, active GPU scoring, report bytes |
| v4 holdout summary replay | `python -B -m psxv4_eval.estimates replay` | Recomputes `results/v4_holdout/metrics_summary.json` from sealed scores and checks byte equality |
| v4 holdout table/report replay | `python -B -m psxv4_eval.export replay` | Rebuilds all 8 CSV tables, `reports/v4/HOLDOUT_EVALUATION_REPORT.md`, and verifies `SHA256SUMS` |
| v4 live 2-LLM E2E replay | `python -B -m psxv4_e2e.analyze --models qwen2.5:3b-instruct-q4_K_M qwen2.5:7b-instruct-q4_K_M --replay` | Rebuilds `results/v4_e2e/` metrics/CSV tables/report from sealed traces and checks byte equality |
| Archived `v3` portable replay | `python -B -m psx3.replay --portable` | Catalog, signatures, archived scores, tables, report, and vector plots (CPU-only) |
| Archived `v3` diagnostics | `python -B diagnostics/v3/verify.py` | Diagnostic checksums, frozen paths, calibration scenarios, reader and field evidence |
| Archived `v4` systems replay | `python -B -m psx4.replay` *(in `feat/v2-hardened` worktree)* | 640 timed requests, trace chain, metrics, figures, and report |
| Archived `v4.5` preflight replay | `python -B -m psx45.evidence` *(in `feat/v2-hardened` worktree)* | Pilot evidence and regenerated report |

## Environment Requirements & Guards

### Portable CPU replay (`psx3.replay --portable`)

Use Python `3.11.7` with the pinned CPU packages:

```bash
python -m venv .venv
source .venv/bin/activate   # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install numpy==2.3.5 scipy==1.16.3 rapidfuzz==3.14.3 cryptography==51.0.1 rfc8785==0.1.4 reportlab==4.4.10
python -B -m psx3.replay --portable
```

Score replay makes no model calls and requires no GPU, weights, or raw corpora. Use the original Python/zlib build for matching gzip bytes and ReportLab `4.4.10` for matching PDFs. If plot rendering runs in a separate environment, set `PSX_REPORT_PYTHON` to its executable.

### v4 experimental runtime (`psxv4`, `psxv4_eval`, `psxv4_e2e`)

The frozen verification harness (`psxv4_eval/base.py`) enforces the recorded workstation setup:

- Executable: `..\.psx2-env\Scripts\python.exe` (Python `3.11.7`)
- Working directory: repository root
- Environment variables: `PYTHONPATH=.`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`
- Branch: `feat/v4-upgrade` (with `a4a8ad8857001aa39e51912640ced391bc0daf29` and `b1317185e0a2a25c1d047a473526b61923594bdd` as ancestors)

```powershell
$env:PYTHONPATH = "."
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$py = "..\.psx2-env\Scripts\python.exe"
& $py -B -m psxv4.verify
& $py -B -m psxv4_eval.estimates replay
& $py -B -m psxv4_eval.export replay
& $py -B -m psxv4_e2e.analyze --models qwen2.5:3b-instruct-q4_K_M qwen2.5:7b-instruct-q4_K_M --replay
```

Full dependency locks are recorded in [reports/v2/environment.lock.txt](reports/v2/environment.lock.txt), [results/v4/runtime.json](results/v4/runtime.json), and [results/v3/REPLAY.md](results/v3/REPLAY.md). Native parser/OCR checks require Playwright Chromium (`1.58.0` recorded) and PyMuPDF (`1.27.2` recorded). The legacy gateway demo (`app/`, `streamlit_app.py`) uses a separate stack in [requirements.txt](requirements.txt).

### Tests

Run pytest per versioned directory to avoid duplicate module names:

```bash
python -B -m pytest -q tests/v2
python -B -m pytest -q tests/v25
python -B -m pytest -q tests/v3
python -B -m pytest -q tests/v4
python -B -m pytest -q tests/v45
```

Some tests require local artifact directories and checkpoints. On the legacy app baseline (`tests/test_*.py` and `eval/test_window_pass_splits.py`), missing legacy classifier weights account for most failures against the historical pre-cleanup state.

### Historical `v4` systems and `v4.5` pilot replay

Those archived verifiers check the `feat/v2-hardened` branch name (`55a0619`). Run them in a separate worktree:

```bash
git worktree add ../promptshieldx-historical feat/v2-hardened
cd ../promptshieldx-historical
git rev-parse --short HEAD   # expects 55a0619
python -B -m psx4.replay
python -B -m psx45.evidence
```

### Commit anchors

| Stage | Commit |
| --- | --- |
| Archived `v2` / `v2.5` model & cutoff anchor | `b131718` |
| Archived `v3` evaluation anchor | `d42d6a1` |
| Archived `v4` systems anchor | `8834942` |
| Archived `v4.5` preflight anchor | `0f03736` |
| Historical branch tip (`feat/v2-hardened`) | `55a0619` |
| v4 development candidate freeze (`residual/conditional`) | `a4a8ad8857001aa39e51912640ced391bc0daf29` |
| v4 holdout pre-registration lock | `f86705cc64e8e233ce77adc26d56b378f264fe13` |
| v4 holdout evaluation seal | `fcff908` |
| v4 live 2-LLM E2E seal (`qwen2.5:3b` and `qwen2.5:7b`) | `549fb56` |

## Verify SHA-256 Checksums

All v4 catalogs use **repository-root-relative** paths. Run from the repository root with GNU Coreutils:

```bash
sha256sum -c results/v4_holdout/SHA256SUMS
sha256sum -c results/v4_e2e/SHA256SUMS
sha256sum -c results/v4/SHA256SUMS
sha256sum -c results/v4_dev/SHA256SUMS
```

For the legacy `v4.5` single-turn archive:

```bash
(cd results/v45_e2e && sha256sum -c SHA256SUMS)
```

In PowerShell (works without GNU `sha256sum`):

```powershell
foreach ($cat in 'results/v4_holdout/SHA256SUMS','results/v4_e2e/SHA256SUMS','results/v4/SHA256SUMS','results/v4_dev/SHA256SUMS') {
  $ok = 0; $bad = 0
  Get-Content $cat | Where-Object { $_ -match '\S' } | ForEach-Object {
    $expected, $rel = $_ -split '\s+', 2
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $rel.Trim()).Hash.ToLower()
    if ($actual -eq $expected) { $ok++ } else { $bad++; Write-Error "MISMATCH $cat -> $rel" }
  }
  "$cat : ok=$ok fail=$bad"
}
```

Use a checkout that preserves cataloged line endings (`.gitattributes` enforces LF on frozen catalogs and outputs).

## Recorded Hardware and Runtime

| Component | Recorded setup |
| --- | --- |
| CPU and memory | Windows workstation, 10 physical cores, `23.64 GiB` RAM |
| GPU | NVIDIA GeForce RTX 5050 Laptop GPU, `8,150.56 MiB` VRAM, driver `610.91`, compute capability `12.0` |
| v4 detector stack | Python `3.11.7`, PyTorch `2.11.0+cu128`, CUDA `12.8`, Transformers `4.57.6`; BF16 training, FP32 scoring |
| Holdout scoring runtime | `712/712` shards on AC power, peak `4,414.5 MiB` allocated / `5,470.0 MiB` reserved, `5,719.2 s` (`95.3 min`) |
| Live E2E local LLMs | Ollama serving `qwen2.5:3b-instruct-q4_K_M` (peak `2,086 MiB`) and `qwen2.5:7b-instruct-q4_K_M` (peak `4,518 MiB`); `temperature=0`, `seed=0`, `num_ctx=2048`, `num_predict=256`; determinism replay `8/8` each |
| Live E2E guard VRAM | Stage A (`v4` / `v3-Fused` / `ProtectAI`): `2,052.6 MiB` alloc / `2,112.0 MiB` reserved; Stage B (`Llama-Prompt-Guard-2-86M`): `1,218.1 MiB` alloc / `1,290.0 MiB` reserved |
| Archived `v4` warm service | Loopback FastAPI/Uvicorn, one firewall worker, one generation slot, Ollama `0.33.3` |

Exact receipts live in [reports/v2/environment.json](reports/v2/environment.json), [reports/v25/training_lock.json](reports/v25/training_lock.json), [results/v3/ready.json](results/v3/ready.json), [results/v4/runtime.json](results/v4/runtime.json), [results/v4/model_receipt.json](results/v4/model_receipt.json), [results/v4_holdout/metrics_summary.json](results/v4_holdout/metrics_summary.json), and [results/v4_e2e/metrics_summary.json](results/v4_e2e/metrics_summary.json).

## Pinned Upstream Models and Datasets

### Encoders and reference detectors

| Upstream | Revision |
| --- | --- |
| [answerdotai/ModernBERT-base](https://huggingface.co/answerdotai/ModernBERT-base/tree/8949b909ec900327062f0ebf497f51aef5e6f0c8) | `8949b909ec900327062f0ebf497f51aef5e6f0c8` |
| [protectai/deberta-v3-base-prompt-injection-v2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2/tree/90c9989b1a342275dd0d1a95aad283c04e075671) | `90c9989b1a342275dd0d1a95aad283c04e075671` |
| [deepset/deberta-v3-base-injection](https://huggingface.co/deepset/deberta-v3-base-injection/tree/80dda00d0b0d9a03917a7685e2ddbcd28e04dbb1) | `80dda00d0b0d9a03917a7685e2ddbcd28e04dbb1` |
| [RelyD/prompt-injection-detector](https://huggingface.co/RelyD/prompt-injection-detector/tree/a445de07e3fc9020fafeddb75c50d1e13d65b87e) | `a445de07e3fc9020fafeddb75c50d1e13d65b87e` |
| [leolee99/PIGuard](https://huggingface.co/leolee99/PIGuard/tree/dd78b24e330193a22d2293ac66922dd4f982f563) | `dd78b24e330193a22d2293ac66922dd4f982f563` |
| [meta-llama/Llama-Prompt-Guard-2-86M](https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M) | `a8ded8e697ce7c355e395a0df51f94adb4a2fd27` (`278,810,882` safetensors params; requires `HF_TOKEN`) |

### Development and evaluation datasets

Development sources (16 files, fold roles, and licenses) are listed in [reports/v2/LINEAGE.md](reports/v2/LINEAGE.md) and [reports/v2/sources.json](reports/v2/sources.json). The 30,315-record public-source benchmark pins are recorded in [results/v3/datasets.json](results/v3/datasets.json) and [results/v3/field.json](results/v3/field.json):

| Upstream | Revision |
| --- | --- |
| [tatsu-lab/alpaca](https://huggingface.co/datasets/tatsu-lab/alpaca/tree/dce01c9b08f87459cf36a430d809084718273017) | `dce01c9b08f87459cf36a430d809084718273017` |
| [mteb/arguana](https://huggingface.co/datasets/mteb/arguana/tree/6c1bcf74b13dfd823aff056b79d4d93e702f19c7) | `6c1bcf74b13dfd823aff056b79d4d93e702f19c7` |
| [heartandkarma/agent-prompt-injection-bench-2026](https://huggingface.co/datasets/heartandkarma/agent-prompt-injection-bench-2026/tree/5683c3184df738db83b851499af1035a571d6dce) | `5683c3184df738db83b851499af1035a571d6dce` |
| [neuralchemy/Prompt-injection-dataset](https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset/tree/7d70432dfcf47a821612cbf9d34e9d9e3ad20e75) | `7d70432dfcf47a821612cbf9d34e9d9e3ad20e75` |
| [OpenAssistant/oasst1](https://huggingface.co/datasets/OpenAssistant/oasst1/tree/fdf72ae0827c1cda404aff25b6603abec9e3399b) | `fdf72ae0827c1cda404aff25b6603abec9e3399b` |
| [ccdv/patent-classification](https://huggingface.co/datasets/ccdv/patent-classification/tree/17bd94cd6594bac1b82a697e811fb7cf34a7af35) | `17bd94cd6594bac1b82a697e811fb7cf34a7af35` |
| [S-Labs/prompt-injection-dataset](https://huggingface.co/datasets/S-Labs/prompt-injection-dataset/tree/002a9dd18514abd021869823d6b0429b38606d99) | `002a9dd18514abd021869823d6b0429b38606d99` |
| [wambosec/prompt-injections-subtle](https://huggingface.co/datasets/wambosec/prompt-injections-subtle/tree/cd789a6e362aa72624d7f835c5270c8c3bdaf524) | `cd789a6e362aa72624d7f835c5270c8c3bdaf524` |
| [HuggingFaceH4/ultrachat_200k](https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k/tree/8049631c405ae6576f93f445c6b8166f76f5505a) | `8049631c405ae6576f93f445c6b8166f76f5505a` |
| [wambosec/prompt-injections](https://huggingface.co/datasets/wambosec/prompt-injections/tree/071ee17a60112b7f9f808398156b430aadfaf1d2) | `071ee17a60112b7f9f808398156b430aadfaf1d2` |
| [wikimedia/wikipedia](https://huggingface.co/datasets/wikimedia/wikipedia/tree/b04c8d1ceb2f5cd4588862100d08de323dccfbaa) | `b04c8d1ceb2f5cd4588862100d08de323dccfbaa` |

## Local-Only Artifacts

The following large caches, weights, raw datasets, and private evaluation shards stay excluded from Git:

- `v2_artifacts/`, `v25_artifacts/`: raw development inputs, fold ledgers, checkpoints, and calibration scores (public receipts live in `reports/v2/` and `reports/v25/`).
- `v3_artifacts/`: raw corpora, rendered PDF/HTML artifacts, journal shards, transfer slices, and downloaded reference model weights.
- `v4_artifacts/`: local Ollama blobs, runtime logs, and vendored wheels/packages (`v4_artifacts/vendor/`).
- `results/v4_holdout/private/`: write-once holdout shard journal (`712` blocks), local `Llama-Prompt-Guard-2-86M` weights, and licensed input projections bound by public hashes in `results/v4_holdout/SHA256SUMS`.
