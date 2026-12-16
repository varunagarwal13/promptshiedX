"""Extended timing confirmation. Never changes the registered pilot ranking."""
from __future__ import annotations

import argparse

import torch

from .artifacts import CONFIGS, REPORTS, read, write
from .pilot import bench
from .protocol import hardware_passed, sign_local


def extended(alias, precision):
    prior = hardware_passed(alias)
    torch.set_num_threads(4)
    cfg = read(CONFIGS / "pilot.json")
    cfg["inference_seconds"] = 60
    cfg["measured"] = 256
    path = REPORTS / "precision" / f"{alias}_{precision}.json"
    if path.exists():
        raise PermissionError("Timing receipt already exists")
    try:
        measured = bench(alias, cfg, precision, prior["microbatch"],
                         prior["gradient_checkpointing"], False)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        measured = {"gate_passed": False, "error_type": type(exc).__name__,
                    "error": str(exc)[:250], "alias": alias, "precision": precision}
    info = {"qualifying_pilot": prior["receipt_sha256"], "settings": cfg,
            "changes_selection": False, "observations": measured}
    print("Extended timing", precision, measured.get("train_sequences_per_s"),
          measured.get("inference_sequences_per_s"), measured.get("gate_passed"),
          write(path, sign_local(info)), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("alias", choices=("modern", "distil", "small", "base"))
    cli.add_argument("precision", choices=("bf16", "fp16"))
    args = cli.parse_args()
    extended(args.alias, args.precision)
