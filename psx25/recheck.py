"""Read-only replay on the original host. Never overwrite a study artifact."""
from __future__ import annotations

import argparse

from psxv2.artifacts import model_root, sha_path
from psxv2.backbone import load_model, tokenizer
from psxv2.inference import Predict, configure, engine_for
from psxv2.observations import score_list
from psxv2.render_cache import Parsed
from psxv2.scoring import Engine
from psxv2.windows import Encoder

from .audit import after_assessment
from .base import ROLES, check, get_rows, signed
from .calibrate import CUTOFFS, verify_thresholds
from .evaluate import VALIDATION, assessment
from .features import observed
from .fit import FIT_MAPS, calculate
from .generate import INPUTS, READS, proof
from .scored import score_file
from .train import checkpoint, digest_lines


def replay_stream(role, part):
    """Recompute one neural ledger in memory. It is never a training source."""
    if role not in READS or part not in INPUTS:
        raise PermissionError("Invalid replay role")
    cfg = after_assessment()
    expected = proof(role, part)["ledger"]
    configure(cfg["fit"]["seed"])
    rows = get_rows(role)
    if part == "modern":
        enc = Encoder(tokenizer(model_root("modern")))
        engine = Engine(enc, Predict(load_model(checkpoint(3), trainable=False).to("cuda"), enc.pad))
    else:
        engine = engine_for("modern", frozen=True)
    generate = score_list if part == "reference" else observed

    def emit(cache):
        for j, unit in enumerate(generate(rows, cache, engine), 1):
            if j % 2000 == 0:
                print("read-only", role, part, j, "/", expected["count"], flush=True)
            yield unit

    with Parsed(ROLES[role]) as cache:
        digest = digest_lines(emit(cache))
    check(digest == expected == proof(role, part)["ledger"], "Score ledger did not replay")
    print("identical stream", role, part, digest)


def recompute(stage):
    after_assessment()
    if stage == "meta":
        check(calculate(True) == signed(FIT_MAPS), "Different coefficients or design")
        target = FIT_MAPS
    elif stage == "scores":
        verify_thresholds()
        for role, receipt in (("threshold", CUTOFFS), ("report", VALIDATION)):
            actual = score_file(get_rows(role), role, replay=True)
            check(actual == signed(receipt)["scores"], "Different scores")
            print("identical", role, actual)
        return
    elif stage == "metrics":
        check(assessment(True) == signed(VALIDATION), "Changed metrics")
        target = VALIDATION
    else:
        raise ValueError("Unsupported verification")
    print("read-only", stage, sha_path(target))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    options = cli.add_subparsers(dest="stage", required=True)
    for name in ("meta", "scores", "metrics"):
        options.add_parser(name)
    stream = options.add_parser("stream")
    stream.add_argument("role", choices=READS)
    stream.add_argument("part", choices=INPUTS)
    args = cli.parse_args()
    if args.stage == "stream":
        replay_stream(args.role, args.part)
    else:
        recompute(args.stage)
