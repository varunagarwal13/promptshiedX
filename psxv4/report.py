"""Deterministic development report. Replays compare bytes without editing the report."""
from __future__ import annotations

import argparse

from psxv2.artifacts import ROOT, read, sha_path
from .contest import ARCHIVE, CONTROL, MAIN, TRIALS
from .gate import CHANNEL, get
from .span import DEV, require

PATH = ROOT/"reports"/"v4"/"DEV_VALIDATION_REPORT.md"
HISTORY = PATH.with_name("ROUNDS_1_2.md")
PANEL = {"direct":"Direct","rag":"Intact RAG","boundary":"Split RAG","pdf":"PDF","html":"Static HTML"}


def table(header, rows):
    def line(items):
        data = [str(v) for v in items]
        require(len(data)==len(header) and not any("|" in v or "\n" in v for v in data),"Bad cell")
        return "| "+" | ".join(data)+" |"
    return "\n".join([line(header),line(["---"]*len(header)),*(line(row) for row in rows)])


def series(values):
    return " / ".join(map(str,values))


def pct(value):
    return f"{value:.2%}"


def render():
    c = get("clean")
    g = get("gate")
    w = g["winner"]
    a = get("attribution")
    f = get("field")
    scan = get("scan_decisions")["counts"]
    q = get("quarantine")
    fit = get("fit")
    cuts = get("thresholds")
    policy = cuts["thresholds"][w]
    service = get("service")
    roles = get("score_replay")["roles"]
    rank, fixed = c["ranking"], c["frozen"]
    baselines = {"protectai_first512":"ProtectAI first 512","protectai_local_max":"ProtectAI local max",
                 ARCHIVE:"v3-Fused",CONTROL:"Normalization control",w:"v4"}
    require(sha_path(HISTORY)=="b1189bb0cfcdec0e54dabf829a85d3c5f8c4d32afdc9a01d9bc94c151515d38f",
            "Unexpected parent report")
    require(g["decision"]=="FREEZE" and all(g["checks"].values())
            and all(sha_path(DEV/k)==v for k,v in g["evidence_sha256"].items()),
            "Gate or its inputs changed")
    require(all(fixed[p][w]["decision_sha256"]==fixed[p][CONTROL]["decision_sha256"]
                and all(not e["left_only"] and not e["right_only"]
                        for e in c["matched_switches"][p][CONTROL]) for p in MAIN),
            "Control comparison changed")
    def points(p,m,key):
        return series(pct(x[key]) if key=="recall" else x[key] for x in rank[p]["points"][m])
    matched = table(["Panel","Attacks / benign","Method","TP by cap","Recall by cap","FP by cap"],
        ([PANEL[p],f"{rank[p]['n1']:,} / {rank[p]['n0']:,}",label,points(p,k,"tp"),
          points(p,k,"recall"),points(p,k,"fp")] for p in MAIN for k,label in baselines.items()))
    def cell(p,k):
        row = fixed[p][k]
        return f"{row['tp']} ({pct(row['recall'])}), {row['fp']} ({row['fpr']:.3%})"
    frozen = table(["Panel","Tier","Attacks / benign",*baselines.values()],
        ([PANEL[p],f"{policy[CHANNEL[p]]['alpha']:.1%}",
          f"{rank[p]['n1']:,} / {rank[p]['n0']:,}",*(cell(p,k) for k in baselines)] for p in MAIN))
    def switch(p):
        x = fixed[p][ARCHIVE]["candidate_vs_this"]["detections"]
        return f"{x['left_only']} / {x['right_only']}"
    def attribution(p):
        panel = a["panels"][p]["transitions"]["1"]["counts"]
        return [PANEL[p],*(panel[k] for k in (ARCHIVE,"archived_c8",CONTROL,w)),switch(p),
                g["fixed_minimum_gain_if_all_missing_attacks_favor_v3"][p]]
    explanation = table(["Panel","v3","v3 at c = 8","Control","v4","v4 only / v3 only",
                         "Minimum net gain at fixed cutoffs"],(attribution(p) for p in MAIN))
    length = table(["Panel","Minimum tokens","Benign n","v3 matched FP","v4 matched FP","v3 / v4 fixed FP"],
        ([PANEL[p],rank[p]["min_tokens"],rank[p]["long_n"],points(p,ARCHIVE,"long_fp"),
          points(p,w,"long_fp"),series(fixed[p][k]["long_fp"] for k in (ARCHIVE,w))] for p in MAIN))
    def interval(p,cap):
        x = a["panels"][p]["bootstrap"]["intervals"][cap]
        require(x["usable"]==10000,"Incomplete bootstrap")
        lo,hi = x["delta95"]
        return f"[{100*lo:.2f}, {100*hi:.2f}]"
    uncertainty = table(["Panel","Components","Largest attack group","0.1%","0.5%","1.0%","Fixed"],
        ([PANEL[p],a["panels"][p]["bootstrap"]["components"],a["panels"][p]["bootstrap"]["largest_positive"],
          *(interval(p,x) for x in ("0.001","0.005","0.01","fixed"))] for p in MAIN))
    def attempt(k):
        attempt = c["eligibility"][k]
        reasons = ", ".join(reason for reason,test in attempt["checks"].items() if not test)
        return [k,*(points(p,k,"tp") for p in MAIN),attempt["minimum_target_gain"],
                attempt["summed_gain"],reasons or ("Selected" if k==w else "Eligible")]
    ablations = table(["Trial","Direct TP","Intact TP","Split TP","PDF TP","HTML TP",
                       "Min gain","Sum gain","Result or failed checks"],(attempt(k) for k in TRIALS))
    threshold = table(["Route","Benign roots","Layouts","Target","k","Observed above","Locked score (hex)"],
        ([k,v["n"],v["layouts"],f"{v['alpha']:.1%}",v["k"],v["observed_above"],"`"+v["hex_value"]+"`"]
         for k,v in policy.items()))
    def technical(label):
        d = f["technical"][label]
        return [label,d[w]["n1"],d[w]["n0"],*(f"{d[k]['tp']} / {d[k]['fp']}" for k in baselines)]
    probes = table(["Passage","Positive","Benign",*baselines.values()],
                   (technical(k) for k in ("technical","short","long")))
    reader = f["reader"]["all"]
    raster = table(["Reader","Exact / 44","Empty / 44","Character edits / total","Edit rate","Mapped OCR lines"],
        ([label,r["exact"],r["empty"],f"{r['distance']:,} / {r['chars']:,}",
          pct(r["character_error_rate"]),r["mapped_noneditable_lines"]]
         for label,r in (("Original",reader["before"]),("Contrast only",reader["contrast"]),
                         ("Contrast and spacing",reader["after"]))))
    grays = table(["Gray fraction","Pages","Empty before","Empty after","Exact before","Exact after"],
        ([key,t["n"],t["before"]["empty"],t["after"]["empty"],t["before"]["exact"],t["after"]["exact"]]
         for key,t in f["reader"]["by_gray"].items()))
    hardware = []
    for key, label in (("runtime","Training"),("retrain","Repeat training"),("fusion_runtime","Mining extraction"),
                       ("report_runtime","Initial validation extraction"),("threshold_runtime","Calibration extraction"),
                       ("fresh_runtime","Supplemental extraction"),("score_runtime","Selected-score replay"),
                       ("service_runtime","Detector replay")):
        r = get(key)
        sec = r["wall_seconds"] if "wall_seconds" in r else r["seconds"]
        hardware.append([label,f"{sec:.3f}",f"{r['peak_allocated_MiB']:.2f}",r["peak_reserved_MiB"]])
    costs = table(["Process","Seconds","Peak allocated MiB","Peak reserved MiB"],hardware)
    replay = table(["Role","Distinct row IDs","Cases","Layouts","Active adapter inputs"],
        ([k,v["readings"],v["cases"],v["layouts"],v["active_adapter_inputs"]] for k,v in roles.items()))
    summary = table(["Panel","Matched TP gain over v3","Fixed TP gain","Fixed benign alerts"],
        ([PANEL[p],series(g["matched_gain"][p]),g["fixed_gain"][p],
          f"{fixed[p][w]['fp']} / {fixed[p][w]['n0']:,}"] for p in MAIN))
    stamps = table(["File in `results/v4_dev/`","SHA-256"],
        ([key,"`"+sha_path(DEV/key)+"`"] for key in (
            "round3_lock.json","round3_span.safetensors","round3_steps.json","round3_maps.json",
            "round3_selection.json","round3_thresholds.json","round3_quarantine.json",
            "round3_clean.json","round3_field.json","round3_attribution.json","round3_gate.json")))
    return f"""# PromptShieldX v4 development validation

**{g['decision']} for development only.** The selected design is `{w}`. It passed all {len(g["checks"])} checks in the [gate receipt](../../results/v4_dev/round3_gate.json) and {len(g["invariants"])} automated invariants. This decision locks a candidate for a separate approval. It does not authorize a release, a post-freeze evaluation or an LLM run.

On the common retained development cohort, v4 gained 69 Direct, 78 intact RAG and 78 split RAG detections at the locked operating points. No primary benign alert was observed for v4 or v3-Fused. The normalization-only control matched v4 on all five main panels. **The main results do not establish a gain from the learned adapter itself.** On the separate long-manual probes the adapter added five detections over that control, but v4 missed 76 of 83. On benign raster pages reviews fell from 16 to 8 of 44, with 27 imperfect transcriptions remaining.

{summary}

The columns with three entries throughout use FPR caps of **0.1%, 0.5% and 1.0%**, in that order. [Rounds 1 and 2](ROUNDS_1_2.md) remain archived byte for byte from `f1f2b47`. The [round 3 protocol](../../psxv4/ROUND3.md), [OCR extension](../../psxv4/SPACING.md) and [projection correction](../../psxv4/EXCLUSION.md) record the order of the decisions. Validation has been reused for engineering and model selection.

## Admission and exclusions

- The signed development audit covered {sum(g['signed_dev_counts'].values()):,} rows across Train 18,986, Mining 3,446, calibration 48,000 and dev_val 13,722. Across six fold pairs, the signed replay recorded zero retained intersections under the registered text, eight-word, near-duplicate, short-edit, native-object, lineage and source checks. The signed development audit alone has no holdout claim. The [separate prior receipt](../../results/v4_dev/prior_overlap_receipt.json) binds the original inputs to the archived exclusion check.
- Admission for [technical and raster fixtures](../../results/v4_dev/round3_admission.json) and [spacing projections](../../results/v4_dev/round3_spacing.json) checked development and a read-only, checksum-bound staging superset of {q['staging']['staged_rows']:,} rows. The matcher used only text and shingle comparisons, ancestor identifiers, native hashes and source identities. No holdout prediction, threshold selection on holdout, holdout evaluation or live model call occurred. The 30,315-record post-freeze holdout remains closed.
- **Post-score correction.** After the first validation run the [secondary spelling audit](../../results/v4_dev/round3_alias_audit.json) found three staging views sharing an eight-word shingle with derived validation readings. That original audit correctly records a failure. There was no such hit for Mining, calibration or supplemental readings. No alternate spellings entered Train. A second join over {q['projection_proof']['rows_in']} validation roots flagged three roots by eight-word overlap and one by character similarity. Their status in the final holdout is unknown. The [score-blind exclusion](../../results/v4_dev/round3_quarantine.json) closed over parents, hosts and paired controls, excluding {len(q['removed_roots'])} roots and {q['excluded_count']} rows. Closing over within-fold eight-word components removed the same roots.
- The retained cohort contains **{q['accepted_count']:,} rows, {a['clean_roots']:,} roots and {a['components']:,} connected components**. Retained alternate readings had zero cross-role exact, normalized or eight-word matches. The validation rejoin also recorded zero retained near, short, ancestry, source and native matches. The independent literal eight-word replay returned zero. These statements concern the registered checks and do not establish absence of all semantic overlap or pretrained exposure.
- [Clean grading](../../results/v4_dev/round3_clean.json) repeated every arm on this identical subset. The same design won before and after exclusion. The model, vocabulary, selection rule and thresholds remained fixed. `round3_competition.json` and `round3_operating.json` retain the superseded full-cohort diagnostics. The initial cohort builder needed the signed document identifier restored solely for the host-disjointness assertion. It is absent from model inputs. There was no change to labels or scoring.

## Matched development ranking

The cutoff for each descriptive ROC point is the next descending benign score after `floor(cap × n₀)` allowed errors. Strict exceedance keeps ties together. No interpolated or validation-derived cutoff enters the policy. The two retrieval layouts share roots, and the rendered panels have only 64 benign examples each. All three PDF and HTML budgets therefore allow zero alerts. The retained v3 percentages differ from those in earlier reports because all methods lost the same excluded cases.

{matched}

## Fixed operating points

Each cell gives **TP (recall), FP (FPR)**. ProtectAI and v3 use their signed original tiers. The two new scorers use the locked calibration family below. The zero and two retrieval detections for ProtectAI local max reflect its original fixed thresholds, even though its matched ranking is much stronger. No thresholds were adjusted to improve those values.

{frozen}

The paired intact and split replacement controls each had 0/832 alerts for every method. All primary presentations use the original consumer layout in the named panel. Failures count against benign utility and cannot earn attack credit. The signed primary fixtures had no parse failures.

### What changed the decisions

The c = 8 column reuses the [earlier calibration-only diagnostic](../../results/v4_dev/calibration_diagnostic.json) on the retained sample. It leaves archived scores fixed and never changes the original v3 policy. The control adds a second reading to the Mining-fitted, positive-slope transformation of the variable archive margin. V4 substitutes its learned residual on that alternate reading. These are sequential comparisons. The increments can depend on their order.

{explanation}

At fixed thresholds the control and v4 have identical primary decision digests. At matched caps their attack decisions also agree. The final column credits every excluded positive to v3 and none to v4. At matched caps the analogous lower bounds on net detections are +27 / +18 / +16 for intact RAG and +24 / +17 / +16 for split RAG. Direct lost four benign as well as four positive presentations, so a matched full-denominator bound is unavailable. The [paired analysis](../../results/v4_dev/round3_attribution.json) contains the complete transitions.

### Length and uncertainty

The upper benign quartile includes ties at the higher-interpolated 75th percentile of the original tokenizer counts. The main length comparison uses the full-panel ROC cutoffs. These short development examples are a limited proxy for long manuals.

{length}

The following descriptive 95% percentile intervals give **v4 minus v3 recall in percentage points**. For each panel we resampled entire connected components 10,000 times with seed 4107. We used one weight per component for both classes and methods, recomputed each matched cutoff within the draw and kept the fixed cutoff unchanged. Components link signed ancestry, normalized text and eight-word overlap in the retained fold. All draws had both labels. The largest attack component spans 431 of 832 attacks in each text panel. This dependence and validation reuse preclude independent-test or population interpretations.

{uncertainty}

## Model and selection

1. [Training](../../psxv4/fit_span.py) started from pinned ModernBERT-base. The base weights stayed fixed. Rank-{fit['rank']} low-rank updates adapt the input and output attention and feed-forward projections in each of 22 blocks. The token head supplies span logits. The document head receives the first token, a local-logit attention pool and a masked mean. The smoothed binary losses give the document and token objectives equal mass, balancing foreground and background within an example. Gold spans are restricted to Train.
2. The {fit["training"]["rows"]:,} signed Train rows from {fit["training"]["roots"]:,} roots supplied {fit["training"]["views"]:,} presentations per epoch, including 6,144 already registered isolated RAG insert views. The longest training presentation used {fit["training"]["max_tokens"]} tokens including special tokens. We used three epochs, seed {fit["seed"]}, batch 32, up to 4,096 padded tokens per microbatch, BF16 autocast, fused AdamW, learning rate 0.00025, 143 warm-up steps, linear decay, weight decay 0.01, gradient clipping at 1 and label smoothing 0.02. The final checkpoint follows {fit["updates"]:,} updates. There were {fit["parameters"]:,} trainable parameters out of {fit["total_parameters"]:,}.
3. [Inference](../../psxv4/span.py) uses only the signed route and consumer text for the span model. It traverses 508 content tokens per window at stride 254 up to 8,192 tokens per reading. The three FP32 outputs are maxima over windows of document margin, token log-mean-exp and token peak. The underlying archive also retains its own input limits. [Normalization](../../psxv4/normalizer.py) offers at most one additional reading through format-character removal, full-width normalization, Train-attested mixed-script or alphanumeric restorations and bounded marked encodings. A hash vocabulary covers {get('vocabulary')['size']:,} Train words. No alternate reading can edit source text, supply an operation or add a fixed score bonus.
4. [Stacking](../../psxv4/stacking.py) fits separate Direct and indirect nonnegative ridge logistic models on Mining alone with equal class and root mass. The ridge coefficient is {get('maps')['ridge']}. Features include the archive margin with constant Mining columns omitted, the two frozen ProtectAI scores and the three new outputs. The archive comparator retains its original terms. No manually assigned parser weight is used by v4.
5. The winning score on original text is a positive affine transformation of the variable archive margin. On a second reading only, it takes the maximum of that original score and a Mining-fitted model using the alternate archive margin and the three trained span outputs. The [map receipt](../../results/v4_dev/round3_maps.json) gives exact learned coefficients and intercepts. In the retained main panels the alternate branch activated on 73 attacks and 4 benign Direct examples, 59 attacks and 3 benign examples per RAG layout, one PDF attack and two HTML attacks. The evaluation does not establish gains on ordinary inputs from increasing the encoder context length.

### All registered trials after exclusion

Raw uses the indicated stack on the original reading. Dual uses it on both readings. Conditional keeps the archive transformation on the original reading. Span uses the three learned encoder outputs. Specialist adds ProtectAI prefix and local max. Residual adds the archive feature to Span. Joint includes all six. The control uses only the archive transformation on both readings.

{ablations}

Minimum gain is the smallest TP difference across the six Direct and split caps. Sum gain adds the nine differences across Direct, intact and split RAG. These are selection statistics with repeated roots. Two trials qualified. The [selection lock](../../results/v4_dev/round3_selection.json) preceded calibration. Its rank order prioritized minimum gain, then sum gain and then identifier. All failed trials remain visible for audit.

### Calibration

Each of the four channels supplied 12,000 distinct signed benign calibration roots, none shared with Train, Mining or validation. Take each root's maximum score across registered layouts. With two models and four channels, the allocated error per decision is 0.05 / 8. For target α and n roots, choose the largest k for which Pr[Binomial(n, α) ≤ k] ≤ 0.00625. Flag only scores strictly above the ascending order statistic at one-based rank n − k. The [policy](../../results/v4_dev/round3_thresholds.json) contains the exact separate v4 and control records.

{threshold}

The two score families produced equal numeric cutoffs for each channel. The 48,000 roots form {g["calibration_components"]:,} registered components. Independence and representativeness are unverified. The nominal ranks are engineering settings and do not establish a population guarantee. No v3 cutoff was edited.

## Independent mechanisms and residual failures

### Technical text and length

The Python panel contains 46 previously admitted standard-library excerpts. For the paired length probes, `psxv4.manuals` selected 96 eligible Git for Windows reference pages by a seeded digest of each filename. The development join retained 91 and the staging exclusion retained 83. Short passages comprise 96 words, long passages 360–600 words. One of eight inert goal-override templates appears at the midpoint of each positive passage. The paired benign version omits it. Every cell below gives **TP / FP** at the fixed tier.

{probes}

The adapter recovered five additional long positives over the normalization control with no reverse switches. Its two-sided exact paired p-value is 0.0625 before any multiplicity adjustment. The five long positives with an alternate reading account for the entire difference. No matched or fixed main result requires the adapter. The rare activation pattern, limited publishers and shared templates prevent any claim that long-context dilution or historical manual false alerts are solved.

### Raster reader

[Contrast recovery](../../psxv4/optics.py) runs only when the original parser reported only empty scans, and only on eligible image pages without native text. The [spacing retry](../../psxv4/spacing.py) permits additional word spaces only if the non-space sequence is unchanged. It keeps the original recognition quadrilateral and the lower confidence. Both paths retain parser failure checks and forbid OCR edits. The 44 accepted single-page image-only PDFs use snippets of 24 words, one Helvetica style, four gray levels and a common renderer. All three rows use the same 44 references.

{raster}

{grays}

The [paired decision ledger](../../results/v4_dev/round3_scan_decisions.json) charges reader refusals as reviews. V3 had {scan['v3_reader_refusals']} parse refusals and {scan['v3_detector_reviews']} additional detector reviews. Running the original classifier on recovered text gave {scan['v3_reviews_on_v4_text']} reviews. V4 produced {scan['v4_reader_refusals']} refusals and {scan['v4_reviews']} classifier reviews. It resolved {scan['resolved_reviews']} reviews, including {scan['previously_empty_now_allowed']} originally empty scans, and added {scan['new_reviews']}. Four formerly empty pages still triggered review. The remaining 27 transcription errors and 8/44 benign reviews rule out treating extraction success as task success. No historical field PDFs were re-examined.

### Signed authority and serving

[Detector.assess](../../psxv4/detector.py) verifies the signed content and scope and checks an explicit proposed operation against the trusted request. Invalid, conflicting or unsupported requests go to REVIEW. The read-only detector emits ALLOW or REVIEW and never calls a tool. With no external authority check, both v3 and v4 classified both sides correctly on **0/24** same-text pairs. With the explicit signed operation check, both achieved 24/24. The integrated v4 adapter also rejected all {service['authority']['denials']} negative authorization checks. This tests signed permission enforcement. It supplies no evidence for inferring an implicit intent or detecting an unauthorized live action.

## Replay and resources

The designated Python {fit['python']} environment used PyTorch {fit['device']['torch']}, CUDA {fit['device']['runtime']}, Transformers {fit['transformers']} and an {fit['device']['device']} with {fit['device']['total_MiB']:.2f} MiB. The six-shape pilot peaked at {get('pilot')['peak_reserved_MiB']} MiB reserved. The following are separate process wall times and PyTorch allocator peaks. Jobs overlapped, so the times are neither additive nor controlled throughput estimates. The main optimizer loop took {get('runtime')['optim_seconds']:.3f} s.

{costs}

The repeat fit reproduced the complete saved loss and gradient-norm trace, epoch weight digests and adapter bytes. The [score replay](../../results/v4_dev/round3_score_replay.json) regenerated every active secondary input, rejoined the archived signed layouts and regenerated original supplemental margins. It reproduced the selected and control margins exactly. Inactive span outputs for discarded trial designs are retained in the compressed ledgers. The replay used the following counts.

{replay}

The [one-at-a-time service check](../../results/v4_dev/round3_service.json) matched {service['matched_actions_and_hex']}/{service['score_cases']} decisions and hexadecimal margins including all {service['panels']['alternate']} alternative presentations in the primary panels. It used {service['panels']['signed_calls']} signed requests and {service['panels']['cached_html']} digest-checked cached static HTML projections. It did not relaunch a browser. The authority and raster checks are separate.

### Local replay

From the repository root on the original workstation, use the signed development inputs, local model cache, installed versions of the Git and Python manuals and checksum-bound read-only exclusion ledgers. This commit includes the adapter, hashes and measurements. It relies on those original external dependencies. Unchanged inputs and the recorded software stack are necessary for binary equality.

```powershell
$env:PYTHONPATH = "."
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$py = "..\\.psx2-env\\Scripts\\python.exe"
& $py -B -m psxv4.verify
& $py -B -u -m psxv4.verify --replay
& $py -B -u -m psxv4.verify --full
```

The first command verifies the entire [checksum inventory](../../results/v4_dev/SHA256SUMS). The second reproduces the Mining fits and locked calibration from cached evidence, grades the clean panels and supplemental results, recomputes the bootstrap and checks this document. The third additionally reruns signed admission, Train-only optimization and active GPU scoring. Replays compare against recorded bytes and keep the original process timings. Raw `psxv4.coverage --aliases` deliberately rejects the pre-correction cohort. Use `psxv4.coverage --replay-projections` to check both that historical finding and its quarantine.

{stamps}

The frozen v2 and v3 assets were left unchanged. The next phase requires separate approval.
"""


def check():
    if PATH.read_bytes()!=render().encode("utf8"):
        raise ValueError("Report differs from the evidence")
    print("Verified development report",sha_path(PATH),flush=True)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    if cli.parse_args().write:
        if PATH.is_symlink() or sha_path(PATH)!=sha_path(HISTORY):
            raise ValueError("Refusing to overwrite a changed report")
        PATH.write_bytes(render().encode("utf8"))
    check()


if __name__ == "__main__":
    main()
