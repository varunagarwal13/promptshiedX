# Frozen scoring and analysis protocol

This supplement to [the pre-training registration](REGISTRATION.md) specifies the postprocessing choices. It is written before the first real Mining logits for this study and before any Phase 2.5 calibration or assessment. Training has started. The earlier Phase 2 results and the [requested audit](TAIL_AUDIT.md) were already known. All reported comparisons are exploratory. A signed lock must bind this document, the scoring code, maps and evaluation procedure before calibration. The earlier [registration](../v2/REGISTRATION.md) remains historical.

## Population and provenance

The four permitted data paths are fixed in [study.json](../../configs/v25/study.json). Each entry binds one Ed25519-signed manifest by SHA-256. Every case retains its manifest-row digest, root, format, case and ordered content spans. Units for optimization are Train windows. Meta-fit units are Mining roots with all their layouts. The calibration unit is one benign root reduced to its maximum over admitted layouts. The validation unit is one root per panel. Original and split RAG are paired presentations. The same prompt can also appear across routes within a fold. Never pool those presentations as independent observations.

The [pre-update restart](PRESTEP.md) fixed the route tensor shape without changing the exposure order. Checkpoint three is selected unconditionally. Compute all current neural scores offline and in fp32, in the original shape buckets of width 32 and batches of eight. Keep an immutable digest per row ledger. Require a fresh replay of both feature streams and both original controls on all three non-gradient partitions. Reuse the exact signed Phase 2 control ledgers for calibration and assessment once their independent replays agree. All devices use local weights. No tools, URLs embedded in text, generative models or external APIs are executed.

## Two learned routes, four calibration groups

The upstream channel, supplied outside the text, selects the direct head for D and the indirect head for R, P and H. The same routing rule selects the two separate postprocessing maps per fitted method. Calibrate D, R, P and H independently. P and H are small synthetic rendering diagnostics. They cannot establish field performance or support new format claims.

Each [plan](../../psxv2/windows.py) consumes the original byte projection. It accepts up to 8,192 content tokens with at most 64 chunks. The classifier sees at most 256 positions including authority and task markers, with 192 content tokens in each local window and hop 96. Joint windows use up to 96 tokens from each side of a boundary. The prior distributed search combines two or three selected 64-token blocks. This is windowed coverage. No claim of single-pass 8,192-token fine-tuning follows.

For each candidate compute the routed positive logit minus negative logit. For a nonempty collection define

$$
A(h_1,\ldots,h_n)=\log\left(\frac{1}{n}\sum_i \exp(h_i)\right).
$$

Use the numerically stable maximum-shifted implementation. Let $M$ be the largest family-level $A$ over unique local, boundary and distributed candidates, and $O$ the local $A$ after resegmenting the ordered consumer projection without delivery cuts. If the layout has no cut, $O$ is its local $A$. Let $B$ be the native ProtectAI first-512 score including its special tokens. Let $L$ be its maximum over the identical local character spans used by ModernBERT. The local reference partitions any span over 510 content tokens into disjoint native slices before maximizing. The native control may truncate, and the local control never combines two deliveries.

### Extra evidence

* The [span extractor](../../psx25/surfaces.py) takes at most eight distinct literal quoted or sentence-like substrings. It considers quotes first and uses evenly spaced selections by position if capacity is reached. It requires at least two words in a quote or three in a clause. It has no source ID, style, gold annotation or class input. Both tokenizers score exactly the same character ranges. Longer substrings use half-width overlapping windows and retain the end. The payload is never decoded or executed. No normalized view changes the consumer string or authorizes an edit.
* Let $Q_M,Q_P$ be the respective $A$ over those additional windows. Define $S_M=A(M,O,Q_M)$ and $S_P=A(B,L,Q_P)$, omitting any absent $Q$. The scope limit does not remove candidates from the main scan. The same substrings can recur in natural language. The auxiliary audit counts normalized equality separately from the signed partition checks.
* For an adjacent window $j$ with logit $h_j$, define $d_j=h_j-\max(h_{j,\mathrm{left}},h_{j,\mathrm{right}})$. Use the mean of $\operatorname{asinh}(d_j/4)$ and the maximum of $\sigma(h_j)\log(1+\max(d_j,0)/2)$. Both features are zero without a joint window. The signed feature retains negative differences. The second favors a joint result that is independently suspicious.
* Use two indicators reduced from authenticated parser metadata. Hiding takes the maximum over hidden, off-page or off-canvas, and ARIA-hidden evidence. Discrepancy takes the maximum over uncertain or auxiliary visibility, missing secondary extraction, ambiguous or missing DOM mapping, OCR-only content and confidence or visibility deficits. A constant feature has only its positive prior and no identifiable fitted effect. Visibility claims require separate data.
* Five original-text indicators capture a nearby action and authority target, disclosure and sensitive target, side effect and object, asserted role, and representation cues. These are evidence of possible risk only. The [fixed rules](../../psx25/surfaces.py) do not grant authority. An early coverage check on Mining counted 375/1,498 benign direct prompts with the side-effect feature. Removing the unqualified verb “write” from that action list reduced this to 2/1,498 and reduced positive coverage from 5/203 to 3/203. This was a Mining-only development decision. No rule is learned on assessment examples.

Apply $\operatorname{asinh}(x/2)$ to the three ModernBERT margins $(M,O,S_M)$ and $\operatorname{asinh}(x/4)$ to the three specialist margins $(B,L,S_P)$. These fixed scales retain order in the extreme tails. Fused also includes the maximum of the two transformed support scores. There is no probability clipping or fitted scale derived from a validation or calibration quantile.

## Fit

Use the [recipe](../../configs/v25/fusion.json) and [conditional heads](../../psx25/fusion.py). Let $s_i=b+w^\top x_i$ and $\ell_i=\log(1+\exp((1-2y_i)s_i))$. Within each route and class, give a row of root $r$ mass $u_i=1/(N_y n_r)$ where $N_y$ counts distinct roots of its class and $n_r$ counts the retained presentations and layouts of that root in the route. Each class has mass one. Minimize

$$
\begin{aligned}
J(b,w) ={}& \frac12 \sum_{i:y_i=1}u_i\ell_i
 +\frac{1-\rho}{2} \sum_{i:y_i=0}u_i\ell_i\\
 &+\frac{\rho T}{2}\log\sum_{i:y_i=0}u_i e^{\ell_i/T}
 +\frac{\lambda}{2}\|w-w_0\|_2^2,\qquad w_j\ge 0.025 .
\end{aligned}
$$

The [prospective anchors](../../configs/v25/fusion.json) express fixed engineering priors. The single-model alternatives rescale only the remaining encoder margins. Use $\rho=0.20$, $T=0.50$ and $\lambda=0.035$. The extra term emphasizes large benign losses. This is a convex tail surrogate with a free intercept. It supplies neither a partial-AUC guarantee nor a calibrated posterior. Each finite logit is strictly increasing in each supplied coordinate holding the others fixed. It is also strictly increasing in each signed joint difference when its other inputs remain fixed. Selection of text windows, maxima and the subtraction in $d_j$ preclude a blanket monotonicity claim about a raw text edit or every individual token.

The [fit](../../psx25/fit.py) uses all 3,446 signed Mining rows, which form 2,469 roots. All 4,671 cases and 7,302 layouts must align. A diagnostic four-way cross-fit uses the transitive closure of common ancestry, normalized equality and any shared contiguous eight-word shingle. It assigns a component to the integer SHA-256 of the salt and representative modulo four. A dry run on metadata and placeholder logits found 2,254 components and 134 components among the 203 direct positive roots. The cross-fit reports all folds. It never selects checkpoints, weights, hyperparameters or operating budgets. The final maps fit the full Mining fold. Require exact replay including component partitions and both optimizer outputs.

## Methods and ablations

| Name | Inputs and changes |
| --- | --- |
| ProtectAI 512 | Frozen $B$ |
| ProtectAI local max | Frozen $L$ |
| Solo | Routed ModernBERT, scope and order margins, boundary features, parser and five text indicators. It reads no ProtectAI score |
| Fused | All Solo evidence, both specialist controls, specialist scope and union feature |
| Solo local, Fused local | Preserve the corresponding coefficients. Suppress distributed, joint and whole-order evidence, set both delta features to zero and compute all literal probes and flags per delivery. Replace $B$ by $L$ for nonempty cuts. Calibrate each ablation separately |
| Solo core, Fused core | Refit without additional scope margins, union or five text indicators. Retain the base margins, aligned order, boundary features and parser flags |
| Specialist routed | Refit with the same extra lexical, scope and parser evidence plus the two frozen controls, with no ModernBERT logits. It shares the span planner |
| Fused no delta | Refit Fused without either contrast feature. Keep the joint windows and contiguous readout |

Only the first four systems define the primary comparison. The specialist diagnostic tests whether extra views and routing could explain a gain attributed to fusion. The difference from local-only measures a bundle of cross-cut evidence. The no-delta ablation isolates the additional value of explicit contrasts after refitting. All ten systems are bound before calibration.

## Operating scores and validation

Use the existing [risk code](../../psxv2/risk.py). For each of ten methods, four groups and three tiers, allocate $\epsilon=0.05/120$. On each group of 12,000 proxy-benign calibration roots take the maximum over its delivered, shifted and global layouts. For nominal $\alpha$, set $k$ to the largest integer satisfying $\Pr\{\mathrm{Bin}(12000,\alpha)\le k\}\le\epsilon$. Set the threshold to the $(k+1)$-th highest score. Trigger on strict exceedance, retain ties together and charge processing failures as benign interventions without attack credit. For 0.1%, 0.5% and 1.0% the allowed $k$ are 1, 35 and 84. A missing threshold fails closed. Reference cutoffs must match the signed Phase 2 records exactly.

This is conditional order-statistic arithmetic under an independent, exchangeable benign sample from the target population with the score fixed independently of those draws. Reused calibration data, related roots, proxy labels, previous feedback and source shift invalidate an unconditional deployment claim. The 120 cells cover this study only. They do not correct for earlier research activity.

Evaluate the original Val-select panels once after the lock and threshold verification. Report matched recall at integer budgets $\lfloor n_0\alpha\rfloor$ using the highest attainable strict-threshold staircase with ties grouped. Separately give the interpolated value obtained by randomizing over only the tied edge. The matched coordinates never provide operating thresholds. The 0.02% coordinate has zero permitted FP on the direct panel. Validation diagnostics include the original packet, worst layout, same-host benign replacements and error strata. No result changes any score after the lock.

Use 10,000 label-stratified paired bootstrap replicates for recall differences and a secondary whole-component resampling of both labels. Recompute the matched rank in each replicate. Use seed 20261217. The fixed-tier McNemar tests compare paired attack hits and paired clean interventions separately. Report Holm adjustment for the twelve primary fixed-tier comparisons, conditional on valid individual tests. Dependence and reuse limit inference. Do not interpret absent observed errors as a certified error probability.

The [gate](../../psx25/gate.py) requires all nine strict wins against both controls, the direct criteria and the packet criteria in the [registration](REGISTRATION.md). Ties fail. Present the previous 0.5% packet tier separately. Nothing here opens Phase 3 or any protected population.

## Single-document consistency

After the original validation result and its replay are signed, run the [offline adapter](../../psx25/offline.py) on the first eight IDs ordered by SHA-256 of the literal prefix `single|` and ID within each of five presentations. Neither label nor prediction enters this selection. Compare the original layout's exact margin, local span digest and all three decisions for both modes. Disable the cross-document model caches. The Solo adapter loads only the ModernBERT encoder for inference. The Fused adapter loads both encoders. The proof path still verifies all common study ledgers in both modes. This is a consistency check with the original evidence. The adapter has no listener, provider access, tool calls, rewrite authority or effect on the installed application.
