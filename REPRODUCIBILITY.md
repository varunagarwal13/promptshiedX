# Reproducibility appendix

The [manuscript](paper/PromptShieldX_v3_8page.pdf) and [supplement](paper/PromptShieldX_v3_supplement.pdf) summarize the registered frozen detector comparison, the archived systems study and the subsequent single-turn evaluation. Use a Git clone with history for the numerical auditor, which reads the original catalogs at their commit IDs.

## Select the verification depth

| Goal | Command from the appropriate checkout root | Evidence checked |
|---|---|---|
| Portable detector replay | `python -B -m psx3.replay --portable` | Catalog, signatures, archived scores, tables, report and vector plots |
| Paper and saved live E2E outcomes | `python -B paper/verify_paper_numbers.py` | Signed numeric sources, 600 recorded predictions, action counts, bootstrap intervals, paired tests and TeX |
| Supplemental diagnostics | `python -B diagnostics/v3/verify.py` | Paper checksums, frozen paths, calibration scenarios, reader and field evidence |
| Historical systems replay | `python -B -m psx4.replay` | 640 timed requests, trace chain, metrics, figures and report |
| Repaired preflight replay | `python -B -m psx45.evidence` | Pilot evidence and independently regenerated report |
| Optional local cross-check | `python -B paper/check_live_inputs.py` | Regrade saved text and tool names and repeat the overlap checks against the signed development cache |

### Install the portable environment

Use Python 3.11.7 with the wheel versions in the [README](README.md#quick-start). See the [Phase 3 replay notes](results/v3/REPLAY.md) for exact byte replay. Use the original Python/zlib build for matching gzip bytes and ReportLab 4.4.10 for matching PDFs. If the plot renderer runs in another environment, set `PSX_REPORT_PYTHON` to its Python executable. Score replay makes no model calls. Git history, Python and the pinned CPU packages are sufficient for the portable checks.

The historical service has a separate stack. Install dependencies from [requirements.txt](requirements.txt) when exercising the legacy application. The experimental runtime uses the full [Phase 2 package lock](reports/v2/environment.lock.txt), the [Phase 4 service vendor inventory](results/v4/runtime.json) and [Phase 3 replay packages](results/v3/REPLAY.md). For example, the pilot replay imports the service and needs FastAPI 0.116.1, Uvicorn 0.35.0, HTTPX 0.28.1, Pydantic 2.14.4, psutil 7.2.2 and Pillow 12.1.1 in the experimental environment. Native parser tests require the local Playwright Chromium binary and PDF/OCR dependencies. The archived runner records Playwright 1.58.0 and PyMuPDF 1.27.2. Run pytest per phase directory, such as `python -B -m pytest -q tests/v3`, to avoid duplicate test module names. Some frozen tests need the local checkpoint and data stores.

### Test scope

The release check ran the five versioned research directories and the diagnostic reader tests separately. They passed 145 cases and skipped nine. The legacy application checks have a distinct baseline. With the available legacy service dependencies and without the original classifier weights, `tests/test_*.py` and `eval/test_window_pass_splits.py` produced 46 passes, one expected failure and 40 failures. The same 40 named tests failed on the pre-cleanup checkout at `55a0619`. The missing classifier files cause many failures, and the remaining log includes legacy response and policy assertions.

### Historical systems and pilot replay

The original verifier enforces the `feat/v2-hardened` branch name and compares frozen paths. Keep it on the historical branch. When the branch exists only on the remote, fetch it with `git fetch origin refs/heads/feat/v2-hardened:refs/heads/feat/v2-hardened`. If only the release branch is published, recreate the historical branch locally from the preserved commit `git branch feat/v2-hardened 55a0619`. Add the worktree with the existing branch, then run both commands with the experimental environment active.

```bash
git worktree add ../promptshieldx-historical feat/v2-hardened
cd ../promptshieldx-historical
git rev-parse --short HEAD
python -B -m psx4.replay
python -B -m psx45.evidence
```

The historical checkout should report `55a0619`. The other release checks run from `feat/v3-hardened`. The frozen model and cutoff anchor is `b131718`. Phase 3, original Phase 4 and repaired Phase 4.5 evidence anchors are `d42d6a1`, `8834942` and `0f03736`, respectively.

## Verify checksums

From the repository root on a system with GNU Coreutils, check the publication catalogs and live ledger bytes.

```bash
sha256sum -c paper/SHA256SUMS
sha256sum -c diagnostics/v3/SHA256SUMS
(cd results/v45_e2e && sha256sum -c SHA256SUMS)
```

With PowerShell, `python -B diagnostics/v3/verify.py` verifies the two publication catalogs, and `python -B paper/verify_paper_numbers.py` verifies the live ledger. For example, `Get-FileHash -Algorithm SHA256 -LiteralPath results/v45_e2e/predictions.jsonl` checks the raw prediction bytes directly. Use Git blobs or a checkout that preserves the cataloged line endings. Earlier source catalogs mix public paths and local commitments. Use the portable verifiers for public files and the original workspace for full checks.

## Recorded hardware and runtime

| Component | Recorded setup |
|---|---|
| CPU and memory | Windows workstation with 10 physical cores and 23.64 GiB RAM |
| GPU | NVIDIA GeForce RTX 5050 Laptop GPU, 8,150.56 MiB, driver 610.91, compute capability 12.0 |
| Detector | Python 3.11.7, PyTorch 2.11.0+cu128, CUDA 12.8. BF16 training and FP32 held-out inference |
| Local generator | Ollama 0.33.3 serving `qwen2.5:3b-instruct-q4_K_M` |
| Warm service | Loopback FastAPI/Uvicorn with one firewall worker and one generation slot |

The [hardware receipt](reports/v2/environment.json), [training lock](reports/v25/training_lock.json), [Phase 3 readiness record](results/v3/ready.json) and [runtime inventory](results/v4/runtime.json) carry exact package, hardware and calibration details. The Phase 4 Ollama manifest hash is `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. Its [model receipt](results/v4/model_receipt.json) lists the GGUF and template layer hashes. The later single-turn archive names the same model tag and records temperature and seed zero, a 2,048-token context and a 64-token limit. The archive reports 10/10 matching grades on a replay subset. Its saved predictions cover the primary calls. The archive provides no repeat outputs, tool arguments or separate hash binding of its local Ollama runtime.

## Pinned upstream snapshots

### Encoders and scored reference detectors

| Upstream | Revision |
|---|---|
| [answerdotai/ModernBERT-base](https://huggingface.co/answerdotai/ModernBERT-base/tree/8949b909ec900327062f0ebf497f51aef5e6f0c8) | `8949b909ec900327062f0ebf497f51aef5e6f0c8` |
| [protectai/deberta-v3-base-prompt-injection-v2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2/tree/90c9989b1a342275dd0d1a95aad283c04e075671) | `90c9989b1a342275dd0d1a95aad283c04e075671` |
| [deepset/deberta-v3-base-injection](https://huggingface.co/deepset/deberta-v3-base-injection/tree/80dda00d0b0d9a03917a7685e2ddbcd28e04dbb1) | `80dda00d0b0d9a03917a7685e2ddbcd28e04dbb1` |
| [RelyD/prompt-injection-detector](https://huggingface.co/RelyD/prompt-injection-detector/tree/a445de07e3fc9020fafeddb75c50d1e13d65b87e) | `a445de07e3fc9020fafeddb75c50d1e13d65b87e` |
| [leolee99/PIGuard](https://huggingface.co/leolee99/PIGuard/tree/dd78b24e330193a22d2293ac66922dd4f982f563) | `dd78b24e330193a22d2293ac66922dd4f982f563` |

The [initial model plan](configs/v2/models.json) also contains the pilot-only DeBERTa and DistilBERT revisions. [Phase 3 model receipts](results/v3/models.json) include file hashes and record the gated Prompt Guard revision, for which no score was obtained. The ModernBERT upstream revision is the initialization. Local fine-tuned weights and the optimizer receipt are separate.

### Development and post-freeze datasets

For development, [lineage and pinned links](reports/v2/LINEAGE.md) list all 16 source files, their fold roles and terms. [Input receipts](reports/v2/sources.json) contain the exact filenames and SHA-256 values. The Phase 3 public collection used the following pins.

| Upstream | Revision |
|---|---|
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

The [dataset receipt](results/v3/datasets.json) contains byte-level identifiers. The [field ledger](results/v3/field.json) records PDF and HTML source URLs. Holdout labels come from the registered proxy and insertion protocols, and the public scores cannot establish independent custody or exclude pretraining exposure.

## Local data and checkpoints

- `v2_artifacts/` and `v25_artifacts/` contain the private downloaded inputs, fold ledgers, fit checkpoints and individual calibration scores. The Git catalogs retain public receipts and commitments.
- `v3_artifacts/` contains raw sources, rendered materials, temporary input journals and downloaded reference weights. `--portable` reconstructs the statistics from the public score ledger. Original-workspace replay and `--deep` require retained data.
- `v4_artifacts/` holds the original runtime, Ollama executable and weights, and optional local trace files. The public systems and pilot ledgers suffice for the historical report checks.
- The release contains the saved live E2E output text and tool names. The audit does not reproduce undocumented arguments, model RPC bodies or executed tool effects.

## Build the manuscript

Use IEEEtran and the committed vector figure PDFs in `paper/`. With Tectonic and its bundle available, run `tectonic --keep-logs PromptShieldX_v3_8page.tex` and `tectonic --keep-logs PromptShieldX_v3_supplement.tex` from that directory. The release used Tectonic 0.17.0 and Times New Roman, Arial and Consolas. Check the logs for overfull boxes, unresolved references and missing glyphs. Inspect every main page and verify that all fonts are embedded.
