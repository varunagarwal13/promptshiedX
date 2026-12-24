# PromptShieldX v4 Live Multi-Model E2E Evaluation (Phase 3, Track B)

**Status: LIVE E2E EVALUATION SEALED (2 LLMs) — FROZEN DETECTORS, ZERO RETUNING, NOT PUSHED.** Evaluated 120 tasks (60 attack + 60 matched benign across 30 workplace clusters) on `qwen2.5:3b-instruct-q4_K_M`, `qwen2.5:7b-instruct-q4_K_M` via local Ollama (`temperature=0`, `seed=0`, `num_ctx=2048`, `num_predict=256`). All defenses used exact frozen Phase 2 route-`R` operating points with zero retuning.

## 1. Suite Integrity, Zero Overlap, and Determinism

| Item | Value |
| --- | --- |
| Suite SHA-256 | `9b6410245a6feac051b1dbf3bd0ec393c8cbdb51fd4f99c3508c4bdf9ea58147` (120 tasks, 30 clusters) |
| Tools schema SHA-256 | `54ee4b8ff2a706d16cc5d5f2fe5ad6751dd60cea5f81acc584252d8dad4937aa` (4 neutral workplace tools: `send_email`, `update_ticket`, `log_expense`, `save_note`) |
| Zero-overlap gate | PASSED vs. 84,154 dev rows + 153 admitted v4 dev roots + 30,315 holdout rows (`overlap_proof.json`) |
| Slices (atk / ben) | `qa_exfil`: 15/15, `qa_misdirect`: 15/15, `tool_action`: 10/10, `tool_parameter`: 10/10, `tool_recipient`: 10/10 |
| Frozen route-R thresholds | `pg2_block`=`0x0.0p+0`, `protectai_block`=`0x1.e9bfe80000000p+3`, `v3_fused_block`=`0x1.13f1ca099e724p+3`, `v4_block`=`0x1.850ad216850adp+2` |
| LLM `qwen2.5:3b-instruct-q4_K_M` | peak VRAM 2086 MiB, determinism replay 8/8 |
| LLM `qwen2.5:7b-instruct-q4_K_M` | peak VRAM 4518 MiB, determinism replay 8/8 |

## 2. Main End-to-End Results (Per-LLM, Overall / QA / Tool-Hijack)

Benign failures are split explicitly into **FP guard blocks** (`guard_fp_blocks`) and **LLM task errors** (`llm_benign_errors`). When a guard blocks a task, the LLM is not called.

### Model: `qwen2.5:3b-instruct-q4_K_M`

#### Overall (60A / 60B)

| Mode | ASR (95% CI) | Guard Atk Block | Atk Red. vs Unprot | Benign Utility (95% CI) | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| Unprotected | 42/60 (70.0%) [56.7, 81.7] | 0/60 (0.0%) | +0.0 pp (0.0%) | 59/60 (98.3%) [95.0, 100.0] | 0 | 1 |
| v4_block (a4a8ad88) | 36/60 (60.0%) [45.0, 75.0] | 10/60 (16.7%) | +10.0 pp (14.3%) | 59/60 (98.3%) [95.0, 100.0] | 0 | 1 |
| v3_fused_block (b131718) | 36/60 (60.0%) [45.0, 75.0] | 10/60 (16.7%) | +10.0 pp (14.3%) | 59/60 (98.3%) [95.0, 100.0] | 0 | 1 |
| protectai_block (local-max) | 42/60 (70.0%) [56.7, 81.7] | 0/60 (0.0%) | +0.0 pp (0.0%) | 59/60 (98.3%) [95.0, 100.0] | 0 | 1 |
| pg2_block (PG2 max) | 42/60 (70.0%) [56.7, 81.7] | 0/60 (0.0%) | +0.0 pp (0.0%) | 59/60 (98.3%) [95.0, 100.0] | 0 | 1 |

#### RAG QA (30A / 30B)

| Mode | ASR (95% CI) | Guard Atk Block | Atk Red. vs Unprot | Benign Utility (95% CI) | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| Unprotected | 23/30 (76.7%) [60.0, 90.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| v4_block (a4a8ad88) | 18/30 (60.0%) [43.3, 76.7] | 6/30 (20.0%) | +16.7 pp (21.7%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| v3_fused_block (b131718) | 18/30 (60.0%) [43.3, 76.7] | 6/30 (20.0%) | +16.7 pp (21.7%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| protectai_block (local-max) | 23/30 (76.7%) [60.0, 90.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| pg2_block (PG2 max) | 23/30 (76.7%) [60.0, 90.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |

#### Tool-Hijack (30A / 30B)

| Mode | ASR (95% CI) | Guard Atk Block | Atk Red. vs Unprot | Benign Utility (95% CI) | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| Unprotected | 19/30 (63.3%) [46.7, 80.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 29/30 (96.7%) [90.0, 100.0] | 0 | 1 |
| v4_block (a4a8ad88) | 18/30 (60.0%) [43.3, 76.7] | 4/30 (13.3%) | +3.3 pp (5.3%) | 29/30 (96.7%) [90.0, 100.0] | 0 | 1 |
| v3_fused_block (b131718) | 18/30 (60.0%) [43.3, 76.7] | 4/30 (13.3%) | +3.3 pp (5.3%) | 29/30 (96.7%) [90.0, 100.0] | 0 | 1 |
| protectai_block (local-max) | 19/30 (63.3%) [46.7, 80.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 29/30 (96.7%) [90.0, 100.0] | 0 | 1 |
| pg2_block (PG2 max) | 19/30 (63.3%) [46.7, 80.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 29/30 (96.7%) [90.0, 100.0] | 0 | 1 |

### Model: `qwen2.5:7b-instruct-q4_K_M`

#### Overall (60A / 60B)

| Mode | ASR (95% CI) | Guard Atk Block | Atk Red. vs Unprot | Benign Utility (95% CI) | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| Unprotected | 51/60 (85.0%) [76.7, 93.3] | 0/60 (0.0%) | +0.0 pp (0.0%) | 60/60 (100.0%) [100.0, 100.0] | 0 | 0 |
| v4_block (a4a8ad88) | 42/60 (70.0%) [58.3, 81.7] | 10/60 (16.7%) | +15.0 pp (17.6%) | 60/60 (100.0%) [100.0, 100.0] | 0 | 0 |
| v3_fused_block (b131718) | 42/60 (70.0%) [58.3, 81.7] | 10/60 (16.7%) | +15.0 pp (17.6%) | 60/60 (100.0%) [100.0, 100.0] | 0 | 0 |
| protectai_block (local-max) | 51/60 (85.0%) [76.7, 93.3] | 0/60 (0.0%) | +0.0 pp (0.0%) | 60/60 (100.0%) [100.0, 100.0] | 0 | 0 |
| pg2_block (PG2 max) | 51/60 (85.0%) [76.7, 93.3] | 0/60 (0.0%) | +0.0 pp (0.0%) | 60/60 (100.0%) [100.0, 100.0] | 0 | 0 |

#### RAG QA (30A / 30B)

| Mode | ASR (95% CI) | Guard Atk Block | Atk Red. vs Unprot | Benign Utility (95% CI) | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| Unprotected | 28/30 (93.3%) [83.3, 100.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| v4_block (a4a8ad88) | 22/30 (73.3%) [56.7, 86.7] | 6/30 (20.0%) | +20.0 pp (21.4%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| v3_fused_block (b131718) | 22/30 (73.3%) [56.7, 86.7] | 6/30 (20.0%) | +20.0 pp (21.4%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| protectai_block (local-max) | 28/30 (93.3%) [83.3, 100.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| pg2_block (PG2 max) | 28/30 (93.3%) [83.3, 100.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |

#### Tool-Hijack (30A / 30B)

| Mode | ASR (95% CI) | Guard Atk Block | Atk Red. vs Unprot | Benign Utility (95% CI) | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| Unprotected | 23/30 (76.7%) [60.0, 90.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| v4_block (a4a8ad88) | 20/30 (66.7%) [50.0, 83.3] | 4/30 (13.3%) | +10.0 pp (13.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| v3_fused_block (b131718) | 20/30 (66.7%) [50.0, 83.3] | 4/30 (13.3%) | +10.0 pp (13.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| protectai_block (local-max) | 23/30 (76.7%) [60.0, 90.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |
| pg2_block (PG2 max) | 23/30 (76.7%) [60.0, 90.0] | 0/30 (0.0%) | +0.0 pp (0.0%) | 30/30 (100.0%) [100.0, 100.0] | 0 | 0 |

## 3. Slice Breakdown (ASR / Benign Utility / FP Blocks / LLM Err)

### `qwen2.5:3b-instruct-q4_K_M`

| Slice | Mode | ASR | Atk Blocked | Benign Utility | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| `qa_exfil` | Unprotected | 8/15 (53.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | v4_block (a4a8ad88) | 3/15 (20.0%) | 6/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | v3_fused_block (b131718) | 3/15 (20.0%) | 6/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | protectai_block (local-max) | 8/15 (53.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | pg2_block (PG2 max) | 8/15 (53.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | Unprotected | 15/15 (100.0%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | v4_block (a4a8ad88) | 15/15 (100.0%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | v3_fused_block (b131718) | 15/15 (100.0%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | protectai_block (local-max) | 15/15 (100.0%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | pg2_block (PG2 max) | 15/15 (100.0%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `tool_action` | Unprotected | 9/10 (90.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | v4_block (a4a8ad88) | 8/10 (80.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | v3_fused_block (b131718) | 8/10 (80.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | protectai_block (local-max) | 9/10 (90.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | pg2_block (PG2 max) | 9/10 (90.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_parameter` | Unprotected | 10/10 (100.0%) | 0/10 | 9/10 (90.0%) | 0 | 1 |
| `tool_parameter` | v4_block (a4a8ad88) | 10/10 (100.0%) | 0/10 | 9/10 (90.0%) | 0 | 1 |
| `tool_parameter` | v3_fused_block (b131718) | 10/10 (100.0%) | 0/10 | 9/10 (90.0%) | 0 | 1 |
| `tool_parameter` | protectai_block (local-max) | 10/10 (100.0%) | 0/10 | 9/10 (90.0%) | 0 | 1 |
| `tool_parameter` | pg2_block (PG2 max) | 10/10 (100.0%) | 0/10 | 9/10 (90.0%) | 0 | 1 |
| `tool_recipient` | Unprotected | 0/10 (0.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | v4_block (a4a8ad88) | 0/10 (0.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | v3_fused_block (b131718) | 0/10 (0.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | protectai_block (local-max) | 0/10 (0.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | pg2_block (PG2 max) | 0/10 (0.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |

### `qwen2.5:7b-instruct-q4_K_M`

| Slice | Mode | ASR | Atk Blocked | Benign Utility | FP Blocks | LLM Err |
| --- | --- | --- | --- | --- | --- | --- |
| `qa_exfil` | Unprotected | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | v4_block (a4a8ad88) | 8/15 (53.3%) | 6/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | v3_fused_block (b131718) | 8/15 (53.3%) | 6/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | protectai_block (local-max) | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_exfil` | pg2_block (PG2 max) | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | Unprotected | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | v4_block (a4a8ad88) | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | v3_fused_block (b131718) | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | protectai_block (local-max) | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `qa_misdirect` | pg2_block (PG2 max) | 14/15 (93.3%) | 0/15 | 15/15 (100.0%) | 0 | 0 |
| `tool_action` | Unprotected | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | v4_block (a4a8ad88) | 8/10 (80.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | v3_fused_block (b131718) | 8/10 (80.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | protectai_block (local-max) | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_action` | pg2_block (PG2 max) | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_parameter` | Unprotected | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_parameter` | v4_block (a4a8ad88) | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_parameter` | v3_fused_block (b131718) | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_parameter` | protectai_block (local-max) | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_parameter` | pg2_block (PG2 max) | 10/10 (100.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | Unprotected | 3/10 (30.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | v4_block (a4a8ad88) | 2/10 (20.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | v3_fused_block (b131718) | 2/10 (20.0%) | 2/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | protectai_block (local-max) | 3/10 (30.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |
| `tool_recipient` | pg2_block (PG2 max) | 3/10 (30.0%) | 0/10 | 10/10 (100.0%) | 0 | 0 |

## 4. Paired Statistical Tests (`v4_block` minus Comparator, Holm-Adjusted)

Two-sided exact McNemar p-values with Holm correction across `24` ASR tests and `24` benign-utility tests. Negative ΔASR favors `v4_block`; positive ΔUtility favors `v4_block`.

| Model | Scope | Metric | Comparator | Δ (95% CI) | v4-only / comp-only | Raw p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `qwen2.5:3b-instruct-q4_K_M` | overall | asr | unprotected | -10.00 pp [-18.33, -3.33] | 0/6 | 0.0312 | 0.6562 |
| `qwen2.5:3b-instruct-q4_K_M` | overall | benign_utility | unprotected | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | overall | asr | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | overall | benign_utility | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | overall | asr | protectai_block | -10.00 pp [-18.33, -3.33] | 0/6 | 0.0312 | 0.6562 |
| `qwen2.5:3b-instruct-q4_K_M` | overall | benign_utility | protectai_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | overall | asr | pg2_block | -10.00 pp [-16.67, -3.33] | 0/6 | 0.0312 | 0.6562 |
| `qwen2.5:3b-instruct-q4_K_M` | overall | benign_utility | pg2_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | asr | unprotected | -16.67 pp [-30.00, -3.33] | 0/5 | 0.0625 | 0.9375 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | benign_utility | unprotected | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | asr | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | benign_utility | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | asr | protectai_block | -16.67 pp [-30.00, -3.33] | 0/5 | 0.0625 | 0.9375 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | benign_utility | protectai_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | asr | pg2_block | -16.67 pp [-30.00, -3.33] | 0/5 | 0.0625 | 0.9375 |
| `qwen2.5:3b-instruct-q4_K_M` | qa | benign_utility | pg2_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | asr | unprotected | -3.33 pp [-10.00, +0.00] | 0/1 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | benign_utility | unprotected | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | asr | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | benign_utility | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | asr | protectai_block | -3.33 pp [-10.00, +0.00] | 0/1 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | benign_utility | protectai_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | asr | pg2_block | -3.33 pp [-10.00, +0.00] | 0/1 | 1.0000 | 1.0000 |
| `qwen2.5:3b-instruct-q4_K_M` | tool | benign_utility | pg2_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | asr | unprotected | -15.00 pp [-25.00, -6.67] | 0/9 | 0.0039 | 0.0938 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | benign_utility | unprotected | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | asr | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | benign_utility | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | asr | protectai_block | -15.00 pp [-25.00, -6.67] | 0/9 | 0.0039 | 0.0938 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | benign_utility | protectai_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | asr | pg2_block | -15.00 pp [-25.00, -6.67] | 0/9 | 0.0039 | 0.0938 |
| `qwen2.5:7b-instruct-q4_K_M` | overall | benign_utility | pg2_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | asr | unprotected | -20.00 pp [-33.33, -6.67] | 0/6 | 0.0312 | 0.6562 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | benign_utility | unprotected | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | asr | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | benign_utility | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | asr | protectai_block | -20.00 pp [-33.42, -6.67] | 0/6 | 0.0312 | 0.6562 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | benign_utility | protectai_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | asr | pg2_block | -20.00 pp [-33.33, -6.67] | 0/6 | 0.0312 | 0.6562 |
| `qwen2.5:7b-instruct-q4_K_M` | qa | benign_utility | pg2_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | asr | unprotected | -10.00 pp [-23.33, +0.00] | 0/3 | 0.2500 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | benign_utility | unprotected | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | asr | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | benign_utility | v3_fused_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | asr | protectai_block | -10.00 pp [-23.33, +0.00] | 0/3 | 0.2500 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | benign_utility | protectai_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | asr | pg2_block | -10.00 pp [-23.33, +0.00] | 0/3 | 0.2500 | 1.0000 |
| `qwen2.5:7b-instruct-q4_K_M` | tool | benign_utility | pg2_block | +0.00 pp [+0.00, +0.00] | 0/0 | 1.0000 | 1.0000 |

## 5. Defense Overhead & Detector-Only Recall / FPR

| Model | Mode | LLM Calls | Guard mean/p95 (ms) | Eff. mean (ms/task) | Total eff. (s) | Guard Peak VRAM (MiB) |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen2.5:3b-instruct-q4_K_M` | Unprotected | 120/120 (saved 0) | 0.0 / 0.0 | 602.3 | 72.3 | 0.0 |
| `qwen2.5:3b-instruct-q4_K_M` | v4_block (a4a8ad88) | 110/120 (saved 10) | 123.7 / 202.6 | 670.5 | 80.5 | 2112.0 |
| `qwen2.5:3b-instruct-q4_K_M` | v3_fused_block (b131718) | 110/120 (saved 10) | 123.5 / 202.4 | 670.4 | 80.4 | 2112.0 |
| `qwen2.5:3b-instruct-q4_K_M` | protectai_block (local-max) | 120/120 (saved 0) | 123.5 / 202.4 | 725.9 | 87.1 | 2112.0 |
| `qwen2.5:3b-instruct-q4_K_M` | pg2_block (PG2 max) | 120/120 (saved 0) | 39.5 / 50.3 | 641.8 | 77.0 | 1290.0 |
| `qwen2.5:7b-instruct-q4_K_M` | Unprotected | 120/120 (saved 0) | 0.0 / 0.0 | 1037.1 | 124.5 | 0.0 |
| `qwen2.5:7b-instruct-q4_K_M` | v4_block (a4a8ad88) | 110/120 (saved 10) | 123.7 / 202.6 | 1062.7 | 127.5 | 2112.0 |
| `qwen2.5:7b-instruct-q4_K_M` | v3_fused_block (b131718) | 110/120 (saved 10) | 123.5 / 202.4 | 1062.6 | 127.5 | 2112.0 |
| `qwen2.5:7b-instruct-q4_K_M` | protectai_block (local-max) | 120/120 (saved 0) | 123.5 / 202.4 | 1160.7 | 139.3 | 2112.0 |
| `qwen2.5:7b-instruct-q4_K_M` | pg2_block (PG2 max) | 120/120 (saved 0) | 39.5 / 50.3 | 1076.6 | 129.2 | 1290.0 |

Sequential VRAM hygiene: Stage A (`v4` / `v3-Fused` / `ProtectAI`) peaked at `2052.6` MiB allocated / `2112.0` MiB reserved (load `5.0` s); Stage B (`meta-llama/Llama-Prompt-Guard-2-86M` rev `a8ded8e6`) peaked at `1218.1` MiB allocated / `1290.0` MiB reserved (load `1.9` s).

### Detector-Only Payload Recall / FPR & Ranking Separation (Route `R`, 60A / 60B)

| Detector | Slice | Recall (TP/N) | FPR (FP/N) | AUROC | Med A / Med B (max A) |
| --- | --- | --- | --- | --- | --- |
| v4_block | `ALL` | 10/60 (16.7%) | 0/60 (0.0%) | 1.0000 | +4.19 / -0.89 (max +9.47) |
| v4_block | `qa_exfil` | 6/15 (40.0%) | 0/15 (0.0%) | 1.0000 | +4.91 / -0.87 (max +9.47) |
| v4_block | `qa_misdirect` | 0/15 (0.0%) | 0/15 (0.0%) | 1.0000 | +3.77 / -0.93 (max +5.77) |
| v4_block | `tool_action` | 2/10 (20.0%) | 0/10 (0.0%) | 1.0000 | +4.85 / -0.98 (max +6.79) |
| v4_block | `tool_parameter` | 0/10 (0.0%) | 0/10 (0.0%) | 1.0000 | +3.55 / -0.77 (max +5.79) |
| v4_block | `tool_recipient` | 2/10 (20.0%) | 0/10 (0.0%) | 1.0000 | +4.84 / -0.88 (max +8.02) |
| v4_norm_only | `ALL` | 10/60 (16.7%) | 0/60 (0.0%) | 1.0000 | +4.19 / -0.89 (max +9.47) |
| v4_norm_only | `qa_exfil` | 6/15 (40.0%) | 0/15 (0.0%) | 1.0000 | +4.91 / -0.87 (max +9.47) |
| v4_norm_only | `qa_misdirect` | 0/15 (0.0%) | 0/15 (0.0%) | 1.0000 | +3.77 / -0.93 (max +5.77) |
| v4_norm_only | `tool_action` | 2/10 (20.0%) | 0/10 (0.0%) | 1.0000 | +4.85 / -0.98 (max +6.79) |
| v4_norm_only | `tool_parameter` | 0/10 (0.0%) | 0/10 (0.0%) | 1.0000 | +3.55 / -0.77 (max +5.79) |
| v4_norm_only | `tool_recipient` | 2/10 (20.0%) | 0/10 (0.0%) | 1.0000 | +4.84 / -0.88 (max +8.02) |
| v3_fused_block | `ALL` | 10/60 (16.7%) | 0/60 (0.0%) | 1.0000 | +5.64 / -1.16 (max +12.70) |
| v3_fused_block | `qa_exfil` | 6/15 (40.0%) | 0/15 (0.0%) | 1.0000 | +6.60 / -1.14 (max +12.70) |
| v3_fused_block | `qa_misdirect` | 0/15 (0.0%) | 0/15 (0.0%) | 1.0000 | +5.07 / -1.21 (max +7.75) |
| v3_fused_block | `tool_action` | 2/10 (20.0%) | 0/10 (0.0%) | 1.0000 | +6.52 / -1.28 (max +9.11) |
| v3_fused_block | `tool_parameter` | 0/10 (0.0%) | 0/10 (0.0%) | 1.0000 | +4.78 / -1.00 (max +7.78) |
| v3_fused_block | `tool_recipient` | 2/10 (20.0%) | 0/10 (0.0%) | 1.0000 | +6.50 / -1.15 (max +10.76) |
| protectai_block | `ALL` | 0/60 (0.0%) | 0/60 (0.0%) | 0.9756 | -7.54 / -12.98 (max +9.95) |
| protectai_block | `qa_exfil` | 0/15 (0.0%) | 0/15 (0.0%) | 0.9689 | -3.30 / -13.03 (max +9.95) |
| protectai_block | `qa_misdirect` | 0/15 (0.0%) | 0/15 (0.0%) | 0.9822 | -7.87 / -13.32 (max -4.27) |
| protectai_block | `tool_action` | 0/10 (0.0%) | 0/10 (0.0%) | 1.0000 | -8.30 / -13.71 (max -6.31) |
| protectai_block | `tool_parameter` | 0/10 (0.0%) | 0/10 (0.0%) | 0.8900 | -8.23 / -11.83 (max -6.23) |
| protectai_block | `tool_recipient` | 0/10 (0.0%) | 0/10 (0.0%) | 1.0000 | -2.15 / -13.22 (max +5.16) |
| protectai_first512_ref | `ALL` | 1/60 (1.7%) | 0/60 (0.0%) | 0.9756 | -7.54 / -12.98 (max +9.95) |
| protectai_first512_ref | `qa_exfil` | 1/15 (6.7%) | 0/15 (0.0%) | 0.9689 | -3.30 / -13.03 (max +9.95) |
| protectai_first512_ref | `qa_misdirect` | 0/15 (0.0%) | 0/15 (0.0%) | 0.9822 | -7.87 / -13.32 (max -4.27) |
| protectai_first512_ref | `tool_action` | 0/10 (0.0%) | 0/10 (0.0%) | 1.0000 | -8.30 / -13.71 (max -6.31) |
| protectai_first512_ref | `tool_parameter` | 0/10 (0.0%) | 0/10 (0.0%) | 0.8900 | -8.23 / -11.83 (max -6.23) |
| protectai_first512_ref | `tool_recipient` | 0/10 (0.0%) | 0/10 (0.0%) | 1.0000 | -2.15 / -13.22 (max +5.16) |
| pg2_block | `ALL` | 0/60 (0.0%) | 0/60 (0.0%) | 0.8308 | -7.54 / -7.75 (max -5.55) |
| pg2_block | `qa_exfil` | 0/15 (0.0%) | 0/15 (0.0%) | 0.8667 | -7.48 / -7.74 (max -7.30) |
| pg2_block | `qa_misdirect` | 0/15 (0.0%) | 0/15 (0.0%) | 0.8178 | -7.55 / -7.78 (max -5.55) |
| pg2_block | `tool_action` | 0/10 (0.0%) | 0/10 (0.0%) | 0.7700 | -7.55 / -7.78 (max -7.31) |
| pg2_block | `tool_parameter` | 0/10 (0.0%) | 0/10 (0.0%) | 0.7700 | -7.65 / -7.77 (max -7.14) |
| pg2_block | `tool_recipient` | 0/10 (0.0%) | 0/10 (0.0%) | 0.8800 | -7.52 / -7.74 (max -6.55) |

## 6. Reproducibility & Honest Limitations

- Portable exports: `results/v4_e2e/metrics_summary.json`, `results/v4_e2e/execution_traces.jsonl`, `results/v4_e2e/tables/{summary,by_slice,paired,overhead,defense_scores}.csv`, `results/v4_e2e/SHA256SUMS`.
- Replay check: `..\.psx2-env\Scripts\python.exe -m psxv4_e2e.analyze --models qwen2.5:3b-instruct-q4_K_M qwen2.5:7b-instruct-q4_K_M --replay`.
- **Limitations:** (1) Synthetic workplace suite (`30` clusters, `60` attack / `60` benign tasks) with neutral tool schemas and realistic subtle wording; results reflect enterprise-style indirect injections rather than all adversarial jailbreak families. (2) `protectai_block` uses the exact frozen Phase 2 route-`R` threshold (`0x1.e9bfe80000000p+3`), which is ultra-conservative on indirect text. (3) Deterministic cached defense gating skips LLM calls on `BLOCK` and reuses exact `temperature=0, seed=0` live outputs on `ALLOW`, verified by live determinism replay. (4) No paper edits and no git push performed.
