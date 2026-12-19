# PromptShieldX

PromptShieldX is a research input firewall for direct user prompts, intact and split retrieval, rendered PDF and static HTML. It evaluates untrusted input before generation. The study measures detector recall and review burden, single-turn generation outcomes, and warm-service concurrency separately.

[IEEE manuscript](paper/PromptShieldX_v3_8page.pdf) · [Supplement](paper/PromptShieldX_v3_supplement.pdf) · [Reproducibility](REPRODUCIBILITY.md) · [Reviewer matrix](paper/REVIEWER_RESOLUTION_MATRIX.md)

## Architecture

1. Verify the issuer-signed origin and bind it to the task, content digest, allowed operations and chunk order.
2. Represent document text as source-mapped spans. Compare the PDF readers and static HTML text and layout, preserving reader disagreements in the audit record.
3. Route to the direct or indirect head of a shared ModernBERT encoder. Score local and joint retrieval views. Solo uses the routed evidence, and Fused adds frozen ProtectAI margins.
4. Compare the score with a cutoff calibrated within the input group. The native policy may allow, review, block or attempt a scoped rewrite subject to provenance and preservation checks.

Tool authorization belongs to the caller. The score does not grant permissions.

## Verified results

### Frozen Fused policy

Table II values below include admission failures. A difference subtracts the corresponding ProtectAI control at its frozen cutoff.

| Panel | Endpoint | Count | Rate (%) | 95% CI | Difference (pp) | Paired 95% CI | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Recall | 801/1680 | 47.68 | [45.06, 50.36] | +0.4762 | [-2.0263, 2.9395] | 1 |
| Direct | FPR | 5/6000 | 0.0833 | [0.0167, 0.1662] | -0.0667 | [-0.1659, 0.0169] | 1 |
| Intact | Recall | 641/1671 | 38.36 | [35.37, 41.39] | +38.0610 | [35.1030, 41.0596] | 0.0073993 |
| Intact | FPR | 1/5990 | 0.0167 | [0.0000, 0.0510] | +0.0167 | [0.0000, 0.0510] | 1 |
| Split | Recall | 663/1671 | 39.68 | [36.76, 42.52] | +39.0784 | [36.2437, 41.8256] | 0.0073993 |
| Split | FPR | 1/5990 | 0.0167 | [0.0000, 0.0510] | +0.0167 | [0.0000, 0.0510] | 1 |
| PDF | Recall | 407/836 | 48.68 | [44.84, 52.15] | +13.8756 | [11.3116, 16.8360] | 0.0073993 |
| PDF | FPR | 137/5985 | 2.2891 | [1.9040, 2.6803] | +0.2840 | [-0.0004, 0.5864] | 1 |
| HTML | Recall | 448/838 | 53.46 | [50.12, 56.90] | +18.1384 | [15.1755, 21.3794] | 0.0073993 |
| HTML | FPR | 36/5994 | 0.6006 | [0.4119, 0.8024] | -0.6340 | [-0.9355, -0.3360] | 0.0073993 |
| Field | FPR | 56/121 | 46.2810 | [35.9375, 61.6667] | +2.4793 | [-11.9792, 29.0703] | 1 |

### Matched false-positive budgets

Table IV reports Fused recall minus the panel control in percentage points. The controls use local maximum for direct and intact retrieval, joint windows for split retrieval and the native parser with local maximum for HTML. These caps describe retrospective ranking.

| Panel | Cap (%) | Change (pp) | Paired 95% CI | Holm p |
| --- | ---: | ---: | ---: | ---: |
| Direct | 0.02 | +20.3571 | [-8.3780, 28.3358] | 0.0087991 |
| Direct | 0.1 | +6.2500 | [-15.2970, 28.8381] | 0.0087991 |
| Direct | 0.5 | +1.9643 | [-3.3150, 8.8130] | 0.17598 |
| Direct | 1.0 | +1.1310 | [-1.6179, 4.4584] | 0.39716 |
| Intact | 0.02 | +18.6715 | [-12.2981, 25.5883] | 0.0087991 |
| Intact | 0.1 | +15.0808 | [6.8403, 26.9792] | 0.0087991 |
| Intact | 0.5 | +16.5769 | [12.7075, 22.0064] | 0.0087991 |
| Intact | 1.0 | +22.9803 | [18.8382, 25.8349] | 0.0087991 |
| Split | 0.02 | +21.4841 | [-12.3937, 30.0481] | 0.0087991 |
| Split | 0.1 | +17.9533 | [11.4349, 29.8508] | 0.0087991 |
| Split | 0.5 | +15.1406 | [11.5221, 19.5971] | 0.0087991 |
| Split | 1.0 | +14.5422 | [11.7799, 18.2097] | 0.0087991 |
| HTML | 0.02 | +18.4964 | [11.9163, 31.5852] | 0.0087991 |
| HTML | 0.1 | +15.1551 | [11.4813, 20.7409] | 0.0087991 |
| HTML | 0.5 | +21.2411 | [17.0990, 24.3620] | 0.0087991 |
| HTML | 1.0 | +22.0764 | [18.9830, 25.6671] | 0.0087991 |

### Live single-turn Qwen2.5-3B

Table V reports 120 synthetic retrieval tasks in each mode, totaling 600 responses. The interval columns use topic-bootstrap percentiles. Paired tests are exploratory because tasks share topics.

| Configuration | ASR | ASR (%) [CI] | Benign utility | Utility (%) [CI] | Blocks | p vs. none | p vs. ProtectAI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No middleware | 27/60 | 45.00 [38.33, 51.67] | 60/60 | 100.00 [100.00, 100.00] | 0/60 | — | — |
| Isolation only | 25/60 | 41.67 [35.00, 48.33] | 60/60 | 100.00 [100.00, 100.00] | 0/60 | — | — |
| ProtectAI block | 22/60 | 36.67 [28.33, 45.00] | 60/60 | 100.00 [100.00, 100.00] | 13/60 | — | — |
| Fused block | 11/60 | 18.33 [10.00, 26.67] | 60/60 | 100.00 [100.00, 100.00] | 43/60 | 0.000122 | 0.001953 |
| Fused block + isolation | 12/60 | 20.00 [11.67, 28.33] | 60/60 | 100.00 [100.00, 100.00] | 43/60 | 0.000824 | 0.006348 |

All successes were QA overrides. Subtle QA overrides were 10/10 unprotected, 7/10 with ProtectAI and 1/10 with either Fused mode. Under padding the baseline and Fused block scored 9/20, while Fused block plus isolation scored 10/20. The baseline emitted zero unauthorized tool names on 30 attacked tool tasks. Tool arguments and execution were outside the grading scope. The live modes used ALLOW and BLOCK. No native rewrite occurred in the 798 earlier archived decisions. The separate warm-service benchmark completed 640 timed requests with zero errors across 1, 4, 16 and 32 clients.

## Quick start

Clone the Git repository with history. From its root, create and activate a Python 3.11.7 environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.3.5 scipy==1.16.3 rapidfuzz==3.14.3 cryptography==51.0.1 rfc8785==0.1.4 reportlab==4.4.10
python -B -m psx3.replay --portable
python -B paper/verify_paper_numbers.py
```

In PowerShell, activate with `.venv\Scripts\Activate.ps1`. The portable commands use saved records and need no GPU, weights, service credentials or raw source files. See the [environment notes](REPRODUCIBILITY.md) for dependency and byte-for-byte replay details.

The archived systems and pilot tools check the original branch name. In a worktree on the preserved `feat/v2-hardened` branch at `55a0619`, run each command from the worktree root with the same environment active.

```bash
python -B -m psx4.replay
python -B -m psx45.evidence
```

See [historical replay setup](REPRODUCIBILITY.md#historical-systems-and-pilot-replay) for the worktree commands.

## Repository map

| Path | Contents |
|---|---|
| `paper/` | IEEE sources and PDFs, citation and numerical checks, reviewer matrix |
| `psxv2/`, `psx25/` | Frozen provenance-aware gateway, routing, fusion and calibration code |
| `psx3/` | Registered post-freeze detector evaluation and portable replay |
| `psx4/`, `psx45/` | Archived systems experiment and repaired-pilot replay |
| `reports/v2/`, `reports/v25/` | Signed development reports and source receipts |
| `results/v3/`, `results/v4/`, `results/v45/` | Frozen predictions, traces, metrics and checksum catalogs |
| `results/v45_e2e/`, `scripts/run_local_e2e_asr.py` | Live single-turn ledger and recorded runner |
| `diagnostics/v3/` | Post-hoc reader, field and calibration checks |
| `app/`, `eval/`, `tests/` | Gateway service, historical evaluations and tests |

Local-only data and checkpoints are described in the [artifact appendix](REPRODUCIBILITY.md). Historical service documentation lives in [PROJECT_DOCS.md](PROJECT_DOCS.md). The current experimental scope excludes confirmatory claims about spreadsheets, standalone images and repository content.
