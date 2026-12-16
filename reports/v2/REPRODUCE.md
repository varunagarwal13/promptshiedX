# Phase 2 engineering reproduction

All commands here run in the repository root in PowerShell. This study has no final-test data loader. The Python modules take no arbitrary data paths. The `held_out_test.json` is a quarantine status document with no row commitments for an unseen population. Its SHA-256 is covered by the inventory. The study cannot verify an intersection against unseen contents.

## Verify committed evidence without local data

From a checkout of the same commit, run the following command with Python 3.11, `cryptography` and `rfc8785` from the [environment lock](environment.lock.txt). It does not load the GPU, download models, access the local artifact directory or need a signing secret.

```powershell
python -B -m psxv2.catalog --check-portable
```

This checks the signed inventory digest, the complete set of portable Phase 2 paths, byte digests and receipt signatures. The output counts all omitted local files as unchecked. Compare the reported public key and inventory hash to a trusted copy of the original commit or separately retained receipt. A replacement repository could supply a new key. Passing this mode does not verify the private evidence, population assumptions or the contents of any protected split.

## Verify this workspace

The local environment lives one directory above the checkout. This repository's default application still calls the legacy gateway. The isolated engineering path does not import the legacy evaluation scripts.

```powershell
$py = '..\.psx2-env\Scripts\python.exe'
$env:PYTHONHASHSEED = '0'
$env:PYTHONUTF8 = '1'
$env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
$env:HF_HOME = (Join-Path (Resolve-Path ..).Path '.psx2-hf')
$env:HF_HUB_DISABLE_TELEMETRY = '1'
$env:HF_HUB_DISABLE_XET = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
& $py -B -m psxv2.catalog --check
& $py -B -m psxv2.verify --development-only
$env:PSX_REAL_DEVELOPMENT = '1'
$env:PSX_REAL_COMPLETE = '1'
& $py -B -m pytest -q -p no:cacheprovider --disable-warnings tests/v2
```

The full local traces, source objects, four development partitions, native controls, scores and safetensors are stored in ignored `v2_artifacts/`. The full check requires the corresponding local bytes. Keep the local signing secret private. A holder of that key could replace signatures. The signature checks establish consistency relative to the committed keys and hashes. They provide no independent oversight.

With both real-data flags set, the suite also [reconstructs the operating points](../../tests/v2/test_numeric_replay.py) from the sealed engineering score logs. It sorts per-root layout maxima, directly sums binomial probabilities at high precision, and checks 60 order statistics, 210 panel/method/tier/layout records and nine primary ROC coordinates for the selected model. It runs no additional inference or calibration fit. The complete test log includes synthetic disclosure, parser, policy, failure, boundary and leakage checks. The [native rewrite tests](../../tests/v2/test_gateway.py) use a deterministic synthetic scorer so they can exercise the exact edit and refusal paths independently of the learned decision boundary.

## Fresh isolated reconstruction

Use a separate empty output store in a fresh checkout for an independent rebuild. Keep the committed inputs under `configs/v2` and preserve the exact registration and amendment files. Move prior run receipts outside the new output store before recording fresh results. Do not regenerate outputs over an existing fitted run. The commands in this section intentionally create new artifacts and are unnecessary for verification of the existing run.

The observed platform was Windows x64, CPython 3.11.7, an RTX 5050 Laptop GPU, physical CUDA capability 12.0 and a PyTorch cu128 wheel. See [the exact installed package versions](environment.lock.txt), [per-distribution metadata hashes](environment.json) and [input pins](../../configs/v2/requirements.in). The model download step fetches pinned weights and tokenizers only. The acquisition step fetches only the public files in the source plan. Neither command requires API credentials. Downloaded Python code from upstream models is disabled.

```powershell
uv venv --python 3.11.7 ..\.psx2-env
uv pip install --python $py --index https://download.pytorch.org/whl/cu128 --default-index https://pypi.org/simple --cache-dir ..\.psx2-cache torch==2.11.0+cu128
uv pip install --python $py --cache-dir ..\.psx2-cache -r configs/v2/requirements.in
uv pip check --python $py --offline --cache-dir ..\.psx2-cache
& $py -B -m psxv2.fetch_models modern small base distil protectai
& $py -B -m psxv2.environment
& $py -B -m psxv2.pilot modern
& $py -B -m psxv2.pilot modern --precision fp16 --probe
& $py -B -m psxv2.pilot base
& $py -B -m psxv2.pilot small
& $py -B -m psxv2.pilot distil
& $py -B -m psxv2.precisions modern fp16
& $py -B -m psxv2.precisions modern bf16
& $py -B -m psxv2.acquire
& $py -B -m psxv2.dataset --audit
& $py -B -m psxv2.dataset --replay
& $py -B -m psxv2.render_cache development
& $py -B -m psxv2.budget
& $py -B -m psxv2.forward_check modern
& $py -B -m psxv2.forward_check distil
```

Installations at a later date may resolve transitive dependencies differently. Compare every package with the committed lock before interpreting a replication. A failed full pilot exits with code 2 when its measurements miss a gate. The hardware selector admits only complete, passing pilot receipts. The fp16 probe cannot qualify a run. The extended runs leave the ranking unchanged. GPU jobs must be serialized for meaningful throughput. No credentials, paid generative API or training of a tool-using model is involved.

For static HTML use the same Chromium executable and version in all stages. Set `PSX_CHROMIUM` explicitly if the local browser is outside the detected installation locations. Chromium uses an ephemeral profile with JavaScript and external requests disabled. The parser lock records executable and OCR model hashes. This setup needs permission to start the local headless browser. It does not connect to a logged-in browser or open external pages.

The compiler of the development partitions uses deterministic hash order, a reserved supply above the calibration caps, complete cross-partition 8-gram conflict checks and a conservative later-group rejection policy. Any residual conflict in an independently reloaded split stops the audit. The replay pass reconstructs all filters and native blobs. Wall-clock values, local signing keys, pilot checkpoint serialization and host versions may differ between machines. Compare row counts, semantic identities, data digests and recorded predictions separately from the surrounding signed receipts.

## Fit and compare

```powershell
$aliasName = 'modern'
& $py -B -m psxv2.training $aliasName
& $py -B -m psxv2.stack_fit $aliasName
& $py -B -m psxv2.predict $aliasName val_select
& $py -B -m psxv2.predict $aliasName val_select --frozen
& $py -B -m psxv2.ranking $aliasName
& $py -B -m psxv2.clusters $aliasName
```

Initially fit ModernBERT. If and only if the six validation differences fail the registered gate, run the same commands once with the second qualifying alias, `distil` on this machine. Each candidate receives exactly one between-epoch mining round. Keep the winner under the registered minimum-difference, mean-difference and first-attempt ordering. A failed ranking is an experimental result. Disclose it even when the second run wins. Neither calibration nor a protected split may trigger another attempt.

The selected alias must reproduce both full validation trace digests before selection is frozen. The profile covers 256 distinct roots per group across the two validation roles including the longest consumer string by UTF-8 byte length. Parser timings are measured while populating the cache. The profile reuses the same cache for both models. Forecasts apply only to these engineering controls. There is no measured provider latency, tool outcome, field traffic or concurrency claim.

```powershell
& $py -B -m psxv2.profile $aliasName
& $py -B -m psxv2.profile $aliasName --frozen
& $py -B -m psxv2.predict $aliasName val_select --repeat
& $py -B -m psxv2.predict $aliasName val_select --frozen --repeat
& $py -B -m psxv2.freeze
& $py -B -m psxv2.render_cache calibration
& $py -B -m psxv2.predict $aliasName calib
& $py -B -m psxv2.predict $aliasName calib --frozen
& $py -B -m psxv2.calibrate
& $py -B -m psxv2.results
& $py -B -m psxv2.diagnostics
& $py -B -m psxv2.error_analysis
& $py -B -m psxv2.smoke
& $py -B -m psxv2.verify
```

`verify` generates an integrity receipt. Use the read-only verification commands at the top on a sealed workspace. After writing the new changelog and test record in an independent run, `python -m psxv2.catalog` seals the resulting local inventory. Reuse the isolated interpreter.

## Gateway contract

The opt-in [adapter](../../app/core/gateway_v2.py) accepts a caller-owned public-key map, an audit path, a tier and an explicit option for offline HTML. The signed fields and inert examples appear in [the smoke probe](../../psxv2/smoke.py). Only an authenticated issuer may bind the task, content digest, schema, group, operations, packet order, expiry, required substrings and verified-effect status. The adapter returns a decision and a nullable text projection. It never forwards the original document to a tool or a language model.

The rewrite contract checks exact required substrings supplied by the orchestrator. It gives no guarantee about paraphrases, missing qualifiers, task semantics or downstream tool safety. If semantic protection cannot be expressed by this narrow contract, withhold the original and require review. An independent deployment would also need a real signing and revocation service, supervised process isolation and hard resource deadlines. This local adapter is for the registered engineering study only.
