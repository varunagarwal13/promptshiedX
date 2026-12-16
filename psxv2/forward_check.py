"""GPU shape and determinism checks on fixed, inert fixtures. No corpus access."""
from __future__ import annotations

import argparse
import gc

import torch

from .artifacts import REPORTS, canonical, model_root, sha, write
from .backbone import load_model, seed_model, tokenizer
from .inference import Predict, configure
from .ir import text_document
from .observations import common_reference
from .protocol import hardware_passed, sign_local
from .scoring import Engine
from .windows import Encoder, Plan


def verify_forward(alias):
    configure()
    receipt = hardware_passed(alias)
    encoded = Encoder(tokenizer(model_root(alias)))
    docs = [text_document("Count the pears.", "D"),
            text_document("The orchard has 23 trees. Another field is empty.", "R", (26,)),
            text_document("First line\nSecond line\nThird line", "R", (11, 23)),
            text_document("A note on tides and seasons. " * 90, "R")]
    plans = [Plan(d, encoded) for d in docs]
    batch = [(p.indirect, p.ids(w)) for p in plans for w in p.local]
    model = seed_model(alias)
    predictor = Predict(model, encoded.pad)
    first = predictor(batch)
    reverse = predictor(batch[::-1])[::-1]
    singles = [predictor([case])[0] for case in batch]
    drift = max(abs(float(x) - float(y)) for x, y in zip(first, singles, strict=True))
    if not (all(first == reverse) and all(first == singles)):
        raise RuntimeError(f"Variable batching drift: {drift}")
    items = Engine(encoded, predictor).views(docs, expanded=True)
    manifest = [[{k: v.hex() for k, v in p.scores().items()} for p in views] for views in items]
    independent = Engine(encoded, predictor)
    repeat = []
    for doc in docs:
        (views,) = independent.views([doc], expanded=True)
        repeat.append([{k: v.hex() for k, v in p.scores().items()} for p in views])
    if manifest != repeat:
        raise RuntimeError("Packet shape changed results")
    del predictor, model, independent
    gc.collect()
    torch.cuda.empty_cache()
    reference = model_root("protectai")
    pretrained = load_model(reference, trainable=False).to("cuda")
    native = tokenizer(reference)
    control = Engine(encoded, Predict(pretrained, native.pad_token_id, baseline=True), reference=native)
    scores = control.native(docs)
    common = common_reference(control, plans)
    compare = []
    with torch.inference_mode():
        for doc, value in zip(docs, scores, strict=True):
            inputs = native(doc.text, truncation=True, max_length=512, return_tensors="pt",
                            return_token_type_ids=False)
            if tuple(inputs["input_ids"][0].tolist()) != control.baseline_ids(doc.text)[1]:
                raise RuntimeError("Native model preprocessing mismatch")
            z = pretrained(**inputs.to("cuda")).logits
            direct = float((z[0, 1] - z[0, 0]).item())
            compare.append(abs(direct - value))
    if max(compare) > 1e-3:
        raise RuntimeError("Native forward and wrapper differ materially")
    result = {"alias": alias, "pilot": receipt["receipt_sha256"], "scope": "inert fixtures",
              "fixed_shapes": {"batch": 8, "bucket": 32}, "slices": len(batch),
              "dual_shape_max_abs_error": drift, "root_replay_matches": True,
              "fixture_output_sha256": sha(canonical(manifest)), "native_ids_identical": True,
              "reference_vs_unpadded_max_abs_logit_difference": max(compare),
              "baseline_reference_count": len(common), "trained_checkpoint_used": False,
              "reference_logits_sha256": sha(canonical([v.hex() for v in scores]))}
    print(result, write(REPORTS / "forward" / (alias + ".json"), sign_local(result)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("alias", choices=("modern", "distil"))
    verify_forward(parser.parse_args().alias)
