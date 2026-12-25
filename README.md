# PromptShieldX (PSX-v5)

PromptShieldX (PSX-v5) is an input firewall for LLM applications handling direct user prompts, retrieved text chunks, rendered PDFs, and static HTML documents. It routes indirect channels (`R`, `P`, `H`) through a pure cross-architecture ensemble of ModernBERT-base (`r=32` LoRA) and DeBERTa-v3-base (`r=16` LoRA) while keeping the direct channel (`D`) on the frozen residual head, applying a three-tier surgical span excision policy (`ALLOW` / `EXCISE` / `BLOCK`) at calibrated IEEE-754 thresholds. Untrusted carrier surfaces are extracted via extended PDF/HTML readers with margin-aware OCR crop recovery, and authority separation between user prompts and retrieved data is enforced independently via Ed25519-signed capability manifests.

Milestone tags preserve the exact commits cited in the manuscript: `v5-freeze` (`c6a2fdc`), `v5-holdout` (`e89cd60`), and `v5-e2e` (`fb492ca`). Detailed step-by-step reproduction instructions live in [ARTIFACT_EVALUATION.md](ARTIFACT_EVALUATION.md).

## Paper-to-Artifact Traceability

| Paper Table / Figure / Claim | Exact Artifact File | Key Contents |
| :--- | :--- | :--- |
| Table I (Holdout & Field Manuals) | [`results/v5_holdout/tables/frozen.csv`](results/v5_holdout/tables/frozen.csv), [`matched.csv`](results/v5_holdout/tables/matched.csv) | Frozen operating-point Recall/FPR and integer-budget matched-FPR Recall (`0.02%`–`1.0%`) across `Direct`, `Intact`, `Split`, `PDF`, `HTML`, `Field`, and `Stress*` |
| Table II-A/B & Fig. 2 (Localization, Dilution, Surgical Pareto, BIPIA) | [`results/v5_holdout/tables/localization.csv`](results/v5_holdout/tables/localization.csv), [`surgical_pareto.csv`](results/v5_holdout/tables/surgical_pareto.csv), [`authority.csv`](results/v5_holdout/tables/authority.csv), [`public_benchmark.csv`](results/v5_holdout/tables/public_benchmark.csv) | Character IoU, 3-tier benign preservation vs. payload removal, 600 authority-reversal pairs (6,000 negative denials), and zero-shot `microsoft/BIPIA` (`n=2,358` overlap-cleaned) |
| Carrier Exposure & OCR Recovery | [`results/v5_holdout/tables/carriers.csv`](results/v5_holdout/tables/carriers.csv), [`holdout_summary.json`](results/v5_holdout/holdout_summary.json) | Per-layer exposure (`annotation`, `metadata`, `aria_label`, `comment`, `ocr`) and empty-scan recovery (`79/80` rescued; `67/67` benign, `12/13` attack) |
| Table III & Fig. 3 (4-LLM Clean & 2-Family Stress E2E) | [`results/v5_e2e/tables/clean_4model_summary.csv`](results/v5_e2e/tables/clean_4model_summary.csv), [`stress_2family_summary.csv`](results/v5_e2e/tables/stress_2family_summary.csv), [`pooled_4model_stats.csv`](results/v5_e2e/tables/pooled_4model_stats.csv), [`stress_2family_stats.csv`](results/v5_e2e/tables/stress_2family_stats.csv) | Live ASR, benign utility split (FP blocks / excision errors / baseline LLM errors), `tau_san` vs. surgical vs. `tau_block` ablation, and Holm-adjusted exact McNemar tests |
| Concurrency Benchmark (640 req, 1–32 clients) | [`results/v5_e2e/tables/concurrency_v5.csv`](results/v5_e2e/tables/concurrency_v5.csv), [`concurrency_summary.json`](results/v5_e2e/concurrency_summary.json) | `640/640` completions (`0` errors/timeouts), `p50`/`p95`/`p99` client & server latency, RPS, and peak reserved VRAM (`1,416`–`1,724 MiB`) |
| Locked Parameters, Equations & IEEE-754 Cutoffs | [`results/v5_phase2/v5_freeze_manifest.json`](results/v5_phase2/v5_freeze_manifest.json) | Linear stack weights, hex cutoffs (`tau_san`, `tau_block`, `p_tok`), `merge_gap_chars=24`, checkpoint SHA-256 digests, and `250/250` replay proof |
| Paired Holdout Tests & Overlap Proofs | [`results/v5_holdout/tables/paired.csv`](results/v5_holdout/tables/paired.csv), [`public_benchmark_overlap.json`](results/v5_holdout/public_benchmark_overlap.json), [`results/v5_phase1/dev_hard_neg_overlap_proof.json`](results/v5_phase1/dev_hard_neg_overlap_proof.json) | 10,000 linked-component bootstrap CIs, Holm-adjusted permutation/McNemar tests, and zero-overlap screening receipts |

## 5-Minute Kick-the-Tires Verification

No GPU, model weights, or network access are required for offline checksum and schema verification.

```bash
python -m venv .venv
source .venv/bin/activate  # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Verify sealed v5 checksum manifests (LF line endings)
sha256sum -c results/v5_phase2/SHA256SUMS
sha256sum -c results/v5_holdout/SHA256SUMS
sha256sum -c results/v5_e2e/SHA256SUMS

# Verify runtime package imports and frozen manifest structure
PYTHONPATH=. python -c "
import json, pathlib
import psxv5.readers, psxv5.surgical_exciser, psxv5.models, psxv5.eval_holdout, psxv5.e2e_analyze
mf = json.loads(pathlib.Path('results/v5_phase2/v5_freeze_manifest.json').read_text(encoding='utf-8'))
assert set(mf['channel_cutoffs']) == {'D', 'R', 'P', 'H'}
print('OK: imports clean; frozen cutoffs:', {k: v['tau_block_hex'] for k, v in mf['channel_cutoffs'].items()})
"
```

Note on `results/v5_phase1/SHA256SUMS`: 12 of 13 entries match directly; `psxv5/readers.py` intentionally differs from its initial digest because the PDF metadata boilerplate filter was added prior to dev training, and its current digest is sealed inside `results/v5_phase2/SHA256SUMS` (13/13).

## Limitations and Known Trade-Offs

- **Zero-shot BIPIA gap vs. PIGuard:** On overlap-cleaned `microsoft/BIPIA` (`n=2,358`), PSX-v5 raises AUROC from `0.4752` (v4) to `0.7056` at `0.00%` frozen FPR (`6.96%` block, `28.58%` excise), but trails PIGuard (`96.95%` recall, `0.17%` FPR, `0.9977` AUROC).
- **Short-document over-redaction in surgical mode:** Locking `p_tok=0.10` (`merge_gap_chars=24`) maximizes payload removal (`95.35%`–`96.11%` on excised RAG/dilution attacks) but over-redacts short imperative benign texts (e.g., `21.60%` preserved across 9 excised direct prompts, and 1 benign QA failure per model in the 4-LLM clean suite).
- **Mid-FPR RAG regularization trade-off:** Hard-negative suppression reduces Field Manual FPR from `39.67%` to `2.48%` and lifts tight-tail (`0.02%`, `0.1%`) and dilution (`+25.19` to `+51.55 pp`) recall, but lowers `Intact`/`Split` recall at `0.5%` and `1.0%` FPR vs. v4 (`-3.83` to `-4.97 pp`).
- **HTML frozen FPR shift:** Extended carrier exposure and the locked HTML threshold raise frozen HTML recall from `48.57%` to `74.70%` (`+26.13 pp`) while shifting frozen HTML FPR from `0.28%` to `1.57%` (matched-FPR recall remains higher at `0.5%` and `1.0%`: `+12.29` and `+15.16 pp`).

## Repository Structure

```text
.
├── ARTIFACT_EVALUATION.md       # 3-tier reproduction guide (CPU audit, holdout, live E2E)
├── CITATION.cff                 # CFF v1.2.0 citation metadata
├── requirements.txt             # Minimal pinned runtime dependencies
├── psxv5/                       # Readers, hard-negatives, exciser, training, holdout & E2E code
├── psxv4/, psxv4_eval/, psxv4_e2e/   # Sealed v4 runtime deps (D-channel residual, normalizer, E2E suite)
├── psxv2/, psx25/, psx3/, psx4/, psx45/  # Sealed upstream IR, screening, metrics, and gateway deps
├── app/                         # Sealed gateway adapter (gateway_v2.py) and keyword rule YAML
├── results/
│   ├── v5_phase1/               # Reader audit, dev hard-negative pool & overlap proof, env audit
│   ├── v5_phase2/               # Candidate comparison, training log, freeze manifest, SHA256SUMS
│   ├── v5_holdout/              # Holdout tables, BIPIA overlap & breakdowns, report, SHA256SUMS
│   ├── v5_e2e/                  # 4-LLM clean, 2-family stress, concurrency tables, traces, SHA256SUMS
│   └── v3/, v4*, v45*           # Sealed historical baselines referenced by holdout/E2E scripts
├── configs/, diagnostics/, paper/, reports/, tests/v*/  # Sealed manifests, reports, and unit tests
└── scripts/run_local_e2e_asr.py # Sealed earlier E2E runner
```

Large model weights (`*.safetensors`), raw document caches, and third-party benchmark downloads are excluded via `.gitignore`.

## License

All rights reserved pending conference publication. Bundled and referenced third-party datasets retain their respective upstream licenses (`microsoft/BIPIA`: MIT; WikiTableQuestions: CC-BY-SA-4.0; Python 3.11 documentation/stdlib: PSF-2.0; Git reference manual: GPL-2.0).

## Citation

```bibtex
@software{agarwal2026promptshieldx,
  author    = {Agarwal, Varun and Srivastava, Muskan and Sengupta, Nilay and Shafi, Nawaz},
  title     = {PromptShieldX: Channel-Routed Indirect Prompt Injection Firewall with Surgical Span Excision and Signed Authority Enforcement},
  year      = {2026},
  url       = {https://github.com/varunagarwal13/promptshieldX},
  version   = {5.0.0}
}
```
