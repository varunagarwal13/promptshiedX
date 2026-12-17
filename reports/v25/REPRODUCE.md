# Reproducing Phase 2.5

Use the repository root in PowerShell. This extension is isolated from the legacy application, evaluation directories and every protected dataset. The local study depends on the original Phase 2 engineering workspace. No command below fetches new data. The [registration](REGISTRATION.md), [training study](../../configs/v25/study.json), [operating protocol](SCORING.md) and [fusion constants](../../configs/v25/fusion.json) describe the scope and decision rule.

## From Git alone

With Python 3.11, `cryptography` and `rfc8785` as in the [environment lock](../v2/environment.lock.txt), use the following read-only check.

```powershell
python -B -m psx25.catalog --check-portable
```

With pytest installed, the following [portable checks](../../tests/v25/test_public_report.py) verify the four stage commitments, code lock, quarantine declarations and public leakage receipt. They also recompute the gate from signed counts, compare the two primary changelog tables and match every CSV decision count to its signed aggregate. Verification of the underlying scores requires the full workspace.

```powershell
python -B -m pytest -p no:cacheprovider -q tests/v25/test_public_report.py
```

The [new index](SHA256SUMS) excludes itself and [its receipt](checksum_receipt.json). The verifier checks all committed Phase 2.5 experiment files, all Phase 2 report signatures and the pinned [original catalog](../v2/SHA256SUMS). The historical root changelog is verified using the [exact archived bytes](PHASE2_ARCHITECTURE_CHANGELOG.md). The current root report is covered by the new index. The original Phase 2 verifier used the former root path directly. Use the new verifier on this branch or check the old verifier at the original commit.

The pinned prior catalog is `ad7f27d5b8e5fcdda24839df8ece4774414f5c211b55d4a9f7bd15c7e68eb9c0`. The same local engineering Ed25519 public key signs both studies, `041ed15a31046d331c3f40399c0e30276433527d76f6d2d3ace47f2ccdf7b4df`. Verify these against an independently retained commit. Local signatures establish consistency relative to that trust anchor. The signing service, independent human adjudication and sealed intersection proof needed for confirmation are outside the study.

The portable check reports how many local files it cannot verify. The new Git evidence contains the method, hashes, aggregate results and the audit’s pseudonymous case IDs. Large archives, tokenizers, checkpoints, parser caches and per-input records remain in the two ignored artifact directories. The local signing key remains private and excluded. The development logs contain digests and observation IDs. Handle them as research data and respect each [source license](../v2/sources.json).

## Full workspace verification

The local environment is the existing isolated CPython 3.11.7 environment with the CUDA 12.8 PyTorch build. Retain the [environment receipt](../v2/environment.json), pinned [backbones](../../configs/v2/models.json), [source archives](../v2/sources.json) and [original data allocation](../v2/allocation.json). These commands read the signed development data. They never enable a test role.

```powershell
$py = '..\.psx2-env\Scripts\python.exe'
$env:HF_HOME = (Join-Path (Resolve-Path ..).Path '.psx2-hf')
$env:HF_HUB_DISABLE_TELEMETRY = '1'
$env:HF_HUB_DISABLE_XET = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
$env:PYTHONUTF8 = '1'
$env:PYTHONHASHSEED = '0'
$env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
& $py -B -m psx25.catalog --check
$env:PSX25_LEDGER_TESTS = '1'
& $py -B -m pytest -q -p no:cacheprovider --disable-warnings tests/v25
& $py -B -m psx25.reconstruct --check
& $py -B -m psx25.audit splits --check
& $py -B -m psx25.audit probes --check
& $py -B -m psx25.diagnose --check
& $py -B -m psx25.tail_followup --check
& $py -B -m psx25.sensitivity --check
& $py -B -m psx25.fixed_interval --check
& $py -B -m psx25.tables --check
& $py -B -m psx25.figure --check
```

Stop on a nonzero exit. The CUDA regression uses a synthetic batch. The registered real-data tests independently compare the calibration ranks with direct high-precision binomial sums. They reconstruct empirical caps and all fixed confusion counts from the score ledger. The logged sign of a raw score is unrelated to threshold exceedance unless the cutoff happens to be zero.

The main leakage check reconstructs the signed input inventory, exact and normalized checks, 8-grams, MinHash plus complete fallback, short-text edit and token checks, and compares the results with the original receipt. The probe check separately counts overlap among new **unlabeled substrings**. Identical short phrases can occur in different documents. The primary checks concern the registered texts, parts and metadata. Neither procedure makes a claim about a protected set.

The [post-hoc component analysis](component_influence.json) removes the largest linked attack group plus its associated controls. It recomputes the empirical rank budgets on the remaining observations, keeps all calibrated thresholds fixed and checks conservation of the full decision counts. The separate [fixed recall analysis](fixed_intervals.json) reuses the paired whole-component sampling scheme for the locked operating decisions. Neither sensitivity analysis entered model selection or the gate.

## Read-only computational replay

The following checks reuse the saved inputs and compare recomputed bytes with the signed evidence. They write no new fitted parameters, scores or thresholds. The first three commands run on CPU. Neural replay requires the same GPU, software versions and floating-point settings. Use one process at a time.

```powershell
& $py -B -m psx25.recheck meta
& $py -B -m psx25.recheck scores
& $py -B -m psx25.recheck metrics
foreach ($role in 'fusion','threshold','report') {
    foreach ($part in 'modern','specialist','reference') {
        & $py -B -u -m psx25.recheck stream $role $part
        if ($LASTEXITCODE -ne 0) { throw 'Neural ledger mismatch' }
    }
}
```

The role names resolve only to Mining, benign calibration and Val-select. The ModernBERT stream supplies its scope, local, ordered, joint and distributed evidence. The specialist stream supplies extra ProtectAI scope evidence. The reference stream reproduces the native and aligned-local controls. The [single-document probe](single_document.json) independently checks the original layouts without a cross-document model cache. It does not route live input or authorize rewriting.

## Recorded production order

The following is the provenance of the original run. The run-producing commands refuse repeated or out-of-order artifacts. Do not rerun them over the signed workspace. Verification uses the read-only commands above.

1. Audit the previously signed development tails with `psx25.tail`. Archive the Phase 2 report. Commit the pre-fit specification. Record the [pre-update correction](PRESTEP.md) and preserve both locks.
2. Run `psx25.train` and `psx25.train --repeat` on the same seed. Checkpoint replay uses temporary output for the second serialization and compares all three epochs to the originals. Verify exposure order with `psx25.reconstruct`.
3. Run `psx25.generate fusion modern`, `psx25.generate fusion specialist` and `psx25.generate fusion reference`. Repeat each command with `--repeat`. Only then run `psx25.fit` and `psx25.fit --repeat`. The two trained routes use the same isolated Mining membership per method. No Val-select example participates in a fit.
4. Sign the complete scoring and analysis lock using `psx25.freeze`. For the `threshold` role, generate the ModernBERT and specialist streams. Replay both streams and the original reference stream with `--repeat`. No new reference file replaces the original. Run `psx25.calibrate` once and `psx25.calibrate --verify` to check the descending ranks against the original ascending construction.
5. For the `report` role, generate the two new streams. Replay them and the reference. Run `psx25.evaluate` once and `psx25.evaluate --repeat`. No result here can authorize a refit.
6. Verify the single-document adapter, audit all development partitions and auxiliary spans, calculate paired transitions and generate the human-readable tables. Run the complete ledger tests before creating the new catalog.

A third party without the original local inputs can check the portable records only. An independent new study must retain a separate key and its own evidence chain. It cannot produce the original signatures. Timings and sampled GPU telemetry are descriptive host measurements. Model selection, calibration and assessment are isolated from them.
