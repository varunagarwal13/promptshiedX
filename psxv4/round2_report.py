"""Render the round-two evidence section from development receipts."""
from collections import Counter
import json

from psxv2.artifacts import ROOT

DEV = ROOT / "results" / "v4_dev"
REPORT = ROOT / "reports" / "v4" / "ROUNDS_1_2.md"
TITLE = "\n## Round 2 continuation\n"


def read(name):
    return json.loads((DEV / name).read_bytes())


def recall(points):
    return " / ".join(f"{100*p['recall']:.2f}%" for p in points)


def table(rows):
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in rows)


def render():
    tail = read("round2_tail.json")
    head = read("round2_direct_head.json")
    admission = read("round2_admission.json")
    fresh = read("round2_fresh_eval.json")
    gate = read("round2_gate.json")
    execution = read("round2_replay.json")
    counts = Counter(r["kind"] for r in admission["accepted"])
    direct, split = (tail["panels"][k]["matched"] for k in ("direct", "boundary"))
    ranking = [["Fused scorer", "Direct recall", "Split recall", "Long split false alerts"], ["---"]*4]
    for k in ("archive", "tail/fused", "tail_peak/fused", "anchored/fused", "anchored_peak/fused"):
        ranking.append([k, recall(direct[k]), recall(split[k]),
                        " / ".join(str(p["long_fp"]) for p in split[k])])
    heads = [["Head objective", "ModernBERT head recall", "Mining-blended recall",
              "Extra long-direct alerts"], ["---"]*4]
    for name, v in head["candidates"].items():
        heads.append([name, recall(v["head_only"]), recall(v["fused"]),
                      " / ".join(map(str, v["long_fp_delta"]))])
    pdf, tech, auth = (fresh[k] for k in ("pdf", "technical", "authority"))
    before, after = pdf["before"], pdf["after"]
    dev, holdout = (admission[k] for k in ("development","holdout_exclusion"))
    improved = read("calibration_diagnostic.json")["validation"]["boundary"]["fused"]
    reader = [
        ["Check", "Archived path", "Round 2 comparison"], ["---"]*3,
        ["Both actions correct on same-text authority pairs",
         f'{auth["archived_both_correct"]}/{auth["pairs"]} scorer decisions',
         f'{auth["both_correct"]}/{auth["pairs"]} authorization decisions'],
        ["Empty OCR refusal on synthetic scans", f'{before["empty"]}/{pdf["n"]}', f'{after["empty"]}/{pdf["n"]}'],
        ["Any parser failure on scans", f'{before["any_failure"]}/{pdf["n"]}', f'{after["any_failure"]}/{pdf["n"]}'],
        ["Exact normalized OCR text with successful parse", f'{before["exact"]}/{pdf["n"]}', f'{after["exact"]}/{pdf["n"]}'],
        ["Technical prose false alerts", f'{tech["frozen_fp"]}/{tech["n"]} archived cutoff',
         f'{tech["narrow_family_fp"]}/{tech["n"]} eight-decision diagnostic cutoff'],
    ]
    checked = ", ".join(execution["compared_outputs"])
    return f"""
**Gate decision {gate['decision']}.** The archived Fused detector remains the reference. No v4 deployment thresholds were fitted. The [round-two registration](../../psxv4/ROUND2.md) fixes the model families and gates before evaluation.

### Ranking and head adaptation

The rows use signed development validation and caps 0.1%, 0.5% and 1.0% in order. The [ranking ledger](../../results/v4_dev/round2_tail.json) also provides Solo, intact RAG, PDF and HTML results. The anchoring penalty retains variable learned coordinates while dropping legacy constant parser terms. The root-weighted tail objective emphasizes large benign losses. None of the four learned Fused maps passed the joint ranking and long-input gate.

{table(ranking)}

The RTX 5050 run adapted two direct heads over frozen ModernBERT representations for {head['updates']} updates each. The designated signed folds supplied {head['train_n']:,} Train roots ({head['train_positive']:,} positives), {head['mining_n']:,} Mining rows to fit the nonnegative blend, and {head['validation_n']:,} validation rows. Gradient updates applied only to the new head. The first run used {execution['cuda']['peak_reserved_mib']} MiB peak PyTorch reserved VRAM and took {execution['cuda']['seconds']} seconds including feature extraction, training and assessment.

{table(heads)}

Both Mining blends assigned the new head zero coefficient. They reproduce the archived ranking with no strict gain.

### Fresh cohort admission and component results

The initial cohort had {dev['rows_in']} roots. The development-index rejection count was {dev['rows_rejected']}. The checksum-bound v3 staging superset added {holdout['rows_rejected']} exclusions. The scanner admitted {holdout['rows_out']} roots ({counts['authority']} authority and {counts['technical']} technical prose). Both joins reported zero retained registered intersections. Checks covered exact text, normalized forms, eight-word shingles, near duplicates, short edits, ancestry, native hashes and source families. The rows all belong to a single development-validation role. The read-only staging index included {admission['staging_bindings']['staged_rows']:,} staged rows. No holdout prediction ledger was opened.

{table(reader)}

The authorization check verifies signed origin, payload binding, declared operation and permission. It applies to known proposals supplied by a trusted caller. All {auth['negative_contract_checks']} negative contract checks yielded review. The comparison measures explicit authorizations for inert read-only examples. Implicit intent recognition, content classification and tool behavior require separate evidence. Permission ALLOW is one necessary condition in an integrated system.

The OCR comparison uses synthetic single-page rasterizations and grades exact normalized transcription separately from reader admission. The archived reader had no empty scans on this cohort, so the retry never fired. This run provides no evidence that the retry fixes empty-scan refusals. The 24 non-exact admitted scans also show why admission alone cannot measure transcription quality. The candidate leaves OCR spans ineligible for rewriting. The technical text is authentic Python standard-library prose delivered through retrieval. The small, single-publisher sample does not measure performance on diverse field manuals. The eight-decision cutoff on this cohort is an archived-score diagnostic.

### Calibration and replay

The eight-decision rank budget recovered archived split-RAG detections to {improved['tp']}/{improved['n1']} with {improved['fp']}/{improved['n0']:,} benign alerts. The exact diagnostic float and hexadecimal cutoffs remain in the first-round tables. Holding the score fixed, this demonstrates a calibration trade-off on development. Connected calibration roots still limit the IID interpretation.

Replay the second round in the designated CUDA-capable Python environment using the original workspace inputs.

    python -B -m psxv4.tail_map
    python -B -m psxv4.direct_head
    python -B -m psxv4.coverage --admit-fresh
    python -B -m psxv4.admission_replay
    python -B -m psxv4.fresh_eval
    python -B -m psxv4.round2_gate
    python -B -m psxv4.verify

Independent reruns checked three outputs byte-for-byte ({checked}). Admission was independently checked by replaying the projections and the exact, normalized and eight-word joins. The full near-duplicate join ran in the original admission. The output catalog also binds the fresh overlap receipt, protocol and full report. Held-out and live LLM evaluation stay closed.
"""


if __name__ == "__main__":
    archived = REPORT.read_text(encoding="utf8").split(TITLE,1)[0].rstrip()
    if REPORT.read_bytes() != (archived + "\n" + TITLE + render()).encode("utf8"):
        raise ValueError("Round two report changed")
    print("Historical report verified.")
