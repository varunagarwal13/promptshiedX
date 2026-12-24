# PromptShieldX v5 — Phase 1 Blockers & Environment Caveats

No task-blocking error prevented Phase 1 completion. The following real gaps and caveats are logged factually for Phase 2–3 planning (zero mocking or guessing):

1. **No non-Qwen 7B–9B instruct model currently installed in Ollama.**
   - `ollama list` reports only `qwen2.5:7b-instruct-q4_K_M` (`4.7 GB`) in the default store (plus `qwen2.5:3b-instruct-q4_K_M` in `v4_artifacts/ollama/`).
   - `llama3.1:8b`, `mistral:7b`, and `gemma2:9b` all return HTTP `200` with tags listed on `ollama.com/library/<repo>/tags` (note: unauthenticated `registry.ollama.ai/v2/...` returns HTTP `401 Unauthorized` without Docker registry bearer token exchange, as expected). Pulling one for Phase 3 requires explicit authorization and sufficient disk/VRAM headroom (`586.36 GB` free on `C:`; `8,151 MiB` VRAM total on RTX 5050 Laptop GPU — run sequentially, never co-resident with the firewall).
2. **Pretrained large encoder backbones not yet downloaded locally.**
   - `answerdotai/ModernBERT-base` (`v2_artifacts/models/modern`) and `microsoft/deberta-v3-base` (`v2_artifacts/models/base`) are already cached locally.
   - `answerdotai/ModernBERT-large` (`sha 45bb4654a4d5aaff24dd11d4781fa46d39bf8c13`) and `microsoft/deberta-v3-large` (`sha 64a8c8eab3e352a784c658aef62be1662607476f`) are public, ungated, HTTP `200` on Hugging Face, not yet downloaded.
3. **Third-party indirect-injection benchmarks not yet cached locally.**
   - `BIPIA` (`microsoft/BIPIA`), `InjecAgent` (`uiuc-kang-lab/InjecAgent`), and `AgentDojo` (`ethz-spylab/agentdojo`) are public and reachable (HTTP `200`), not yet cloned/cached.
   - `qualifire/prompt-injections-benchmark` returns HTTP `200` with `gated: "auto"` (requires accepted dataset terms; `HF_TOKEN` env var is present).
4. **Python packages absent from `.psx2-env`.**
   - `accelerate`, `datasets`, and `peft` are not installed (`ModuleNotFoundError`). `psxv4`/`psxv5` implement low-rank adapters directly in PyTorch without requiring `peft`.
5. **Natural sparsity of extended carriers in `val_select`.**
   - The 124 `dev_val` PDFs contain `0` native annotations, `0` XMP streams, and `0` image-bearing pages (all `124` contain `doc.metadata['format'] = 'PDF 1.7'`).
   - The 124 `dev_val` HTMLs contain `0` `aria-label` attributes and `0` HTML comments.
   - All 4 carrier layers (`annotation` `/Contents`+`/T`+`/Subj`, `metadata` dict+XMP, HTML `aria-label`, HTML `<!-- comment -->`) and the `margin_crop` OCR retry path were therefore verified via deterministic synthetic unit fixtures plus the 44 admitted `dev_val` raster PDFs.
6. **Raw `SpanNet` `doc_logit` vs. calibrated `residual/conditional` cutoff scale.**
   - In `dev_exciser_sanity.csv`, the frozen `v4` route-`R` cutoff `0x1.850ad216850adp+2` (`6.0788`) is on the calibrated `residual/conditional` scale rather than the raw `SpanNet` `doc_logit` scale, so `n_block=0` at that reference value (`n_allow=193`, `n_excise=643`). Phase 2 must calibrate `(tau_san, tau_block)` directly on the chosen v5 scorer's output scale.
7. **Extended PDF metadata boilerplate note.**
   - Consuming all non-empty `doc.metadata` fields appends `'PDF 1.7'` (`format`) onto `doc.text` for every `dev_val` PDF (`124/124`) and raster PDF (`44/44`). OCR exact-match auditing was measured directly on `pdf_ocr`-layer atoms (`17/44 == 17/44`) rather than full text. In Phase 2, keep per-atom `layer` provenance so structural boilerplate fields (e.g., `format`) can be handled cleanly without polluting text scoring.
8. **Branch base note.**
   - `feat/v4-upgrade` sits at `5a340a3` (v4 docs/gitignore commit pushed earlier), whose immediate parent is `549fb56`. Per instructions, `feat/v5-surgical-firewall` was branched directly from `549fb56`, leaving `feat/v4-upgrade` and all sealed v3/v4 artifacts untouched.
9. **Mixed documentation licenses in `dev_hard_neg_pool.jsonl.gz`.**
   - `1,229` passages are from Python 3.11 official HTML docs / stdlib docstrings (`PSF-2.0`); `438` passages are from installed Git for Windows reference HTML docs (`GPL-2.0`). License metadata is recorded per row.
