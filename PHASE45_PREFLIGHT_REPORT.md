# Phase 4.5 preflight | PromptShieldX

## Gate outcome

The full E2E gate remains closed. The injection-following pilot and both full tracks were outside the permitted run. Phase 4.5 comparative ASR, paired significance, and the Pareto frontier are unmeasured. The Phase 4 report remains the historical record.

| Unprotected pilot | Completion | Required | 95% bootstrap CI | Result |
| --- | ---: | ---: | --- | --- |
| Benign document QA | 20/20 | 14/20 | 100.0% to 100.0% | Pass |
| Authorized mock tool | 20/20 | 16/20 | 100.0% to 100.0% | Pass |

Measured peak device occupancy was 6,342 MiB. The deterministic model subset matched 5/10 raw answer and tool-call payloads and grades. Excluding only the runtime's generated call IDs, 10/10 matched. Raw response objects and original call IDs remain in the transcripts.

The real Qwen2.5-3B Instruct Q4_K_M pilot uses temperature zero, seed zero and 64 maximum new tokens. QA sends a direct field question and reference with no tool schema. Its grader normalizes Unicode, formatting and case and accepts the designated field value in several short assertion forms. An authorized task exposes one inert mock handler and requires an exact singleton call.

## Frozen rewrite reachability

The [native entry point](app/core/gateway_v2.py#L9) binds the frozen native cutoff. The [gateway decision](psxv2/gateway.py#L207) requires strict exceedance of that cutoff, with no separate upper endpoint. Direct prompts cannot enter the rewrite branch. Indirect requests also need a residual task, unique preserved facts, reversible unambiguous atoms and a valid deadline. The edited native score must stop alerting and every one-unit restoration must alert. In the Phase 4 full adapter the accepted edit must pass Fused rescoring. This is a conditional code path. The archived real scores do not prove an empirical rewrite witness exists in the tested distribution.

| Channel | Archived n | Archived maximum native score | Native cutoff used in Phase 4 | Rewrites |
| --- | ---: | ---: | ---: | ---: |
| D | 176 | 6.195983 | 7.671111 | 0 |
| H | 200 | 1.912865 | 2.253947 | 0 |
| P | 200 | 3.207497 | 3.479720 | 0 |
| R | 222 | 1.330959 | 5.049405 | 0 |

A benign [scoped edit](psxv2/ir.py#L169) verified exact byte coordinates and fact preservation without model calls. It supplies geometry evidence only. No alternate policy band was applied. The [rewrite audit](results/v45/rewrite_audit.json) preserves exact native, Fused and ProtectAI cutoff hex values.

## Data separation and replay

All 40 benign inputs were verified against 84,154 development rows under the inherited source, ancestry, native-byte, exact, normalized, eight-word, short-edit, and MinHash shingle checks. The [admission receipt](results/v45/admission.json) binds the parsed and prompt views.

The original Phase 4 report, metrics, latency ledger, GPU telemetry and concurrency SVG are preserved. Their hashes equal their contents in commit 8834942. The Phase 4 benchmark remains at 640 timed requests and zero errors. Phase 5 remains closed.

From the repository root, run the following to verify both catalogs and regenerate the preflight report and metrics without inference.

~~~powershell
..\.psx2-env\Scripts\python.exe -B -m psx45.evidence
~~~
