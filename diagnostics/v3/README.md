# Reproducing the v3 diagnostic

All commands run from the repository root, using the Phase 2 Python environment with the Phase 3 dependencies. Use normal Python with assertions enabled. On PowerShell, set `$env:PYTHONPATH=(Get-Location).Path` and activate the appropriate environment. For offline checks on the committed artifacts run

```powershell
python -B diagnostics/v3/verify.py
python -B paper/verify_paper_numbers.py
python -B -m pytest -q -p no:cacheprovider diagnostics/v3/test_reader.py tests/v2/test_gateway.py
```

The first command also uses the retained RFC 8785 package. The last test suite starts a headless offline Chromium instance. The original checkout, upstream git history, signed development cache, private Phase 3 native and input shards, Phase 2.5 calibration scores, pinned weights and the GPU are required for full replay. The manifests are local attestations. Do not substitute regenerated splits.

## Full replay

Use the following order in a separate worktree with the retained data mounted at their original relative paths. Each script writes only its derived ledger. Keep the checked-in checksums for comparison.

```powershell
python -B diagnostics/v3/signatures.py
python -B diagnostics/v3/structures.py
python -B diagnostics/v3/analytic.py
python -B diagnostics/v3/summary.py --analytic
python -B diagnostics/v3/budget.py
python -B diagnostics/v3/effect.py
python -B diagnostics/v3/field.py
python -B diagnostics/v3/summary.py
python -B diagnostics/v3/archive.py
python -B diagnostics/v3/fetch.py
python -B diagnostics/v3/fresh.py
python -B diagnostics/v3/verify.py
```

* **Attribution.** The analytical reconstruction uses exact frozen margins and independently reconstructs the lexical and parser maxima. The second read observes the original GPU feature bundles in memory and checks their canonical digests. The transient observer calls the unmodified prediction function with the same inputs. No fitted state is saved. Each field entry records the individual margins and weighted coordinates, including zero terms, local count and scores. The separate keyword-control severity is from the standard view. Native rule indices refer to the zero-based order of the frozen YAML list. These binary matches are not Fused vetoes. Subtracting one group of terms leaves the union fixed. Neutralizing an entire branch of a deployed model would be a different experiment.
* **Budgets.** Only budget.py computes cutoffs, exclusively from signed calibration. The replay in effect.py evaluates existing margins at every scenario. Counts named alert0 and alert1 exclude admission failures. Missing counts are zero. Add fail0 to alert0 for fail-closed workload. Unavailable positives remain in n1 without detection credit. Never install these counterfactual values as settings.
* **Archives.** No native documents or source text are redistributed. The structural scan covers every archived empty-scan failure. Only the benign cases enter the retry comparison. exact collapses whitespace while preserving case and punctuation. normalized also applies the original NFKC, case folding and ignorable-character rule. A successful parse can be wrong. Keep the production refusal when accuracy is unknown.
* **Public check.** The first twelve [March 2025 math.CO entries](https://arxiv.org/list/math.CO/2025-03?show=25) were selected in order. Download original bytes to `../audit3/public` using fetch.py. [2503.00759](https://arxiv.org/abs/2503.00759) was withdrawn and returned HTTP 404. The URLs can change. For byte-level reproduction use the recorded hashes in admission.json and the retained cache. Do not replace missing or revised files. Admission uses the native file digest and unmodified PyMuPDF plain-text extraction before invoking the paired reader. It checks every signed development view and the staged projections of all main Phase 3 IDs. It does not compare unextracted image pixels for semantic similarity, and does not assert independence from prior pretraining. Only the screened subset is used for parser evaluation. The sample tests supported-file handling and is too small and unlike the archived OCR pages to validate OCR accuracy.

## Typesetting

Use a cached IEEEtran Tectonic distribution with the named Windows fonts and an output directory outside the repository. The build uses Tectonic's XeTeX path. Check the final logs for overflow and reference problems, then render each PDF with Poppler for review.

```powershell
tectonic -C --keep-logs --keep-intermediates -o ../paper-build paper/PromptShieldX_v3_8page.tex
tectonic -C --keep-logs --keep-intermediates -o ../paper-build paper/PromptShieldX_v3_supplement.tex
```

The older paper catalog is available via `git show 55a0619:paper/SHA256SUMS`. The current paper catalog covers both manuscripts, the supplement, plotting sources, vector inputs, updated reviewer matrix and number verifier. The separate diagnostics catalog covers the root audit, diagnostic scripts and ledgers, and the current paper catalog. These are SHA-256 checksums, not a new independent signature.
