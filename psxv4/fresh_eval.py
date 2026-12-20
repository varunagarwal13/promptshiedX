"""Evaluate admitted benign reader/prose cases and inert authority contracts."""
from dataclasses import replace
import gc
import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import torch

from psx25.base import signed, OUT
from psx25.features import view_block
from psx25.fit import FIT_MAPS
from psx25.fusion import recipe, predict
from psx25.train import checkpoint
from psxv2.artifacts import ROOT, canonical, model_root, sha, sha_path, verify
from psxv2.backbone import load_model, tokenizer
from psxv2.inference import Predict, configure, engine_for
from psxv2.ir import text_document
from psxv2.native import TASK, POLICY
from psxv2.observations import block_scores
from psxv2.scoring import Engine
from psxv2.windows import Encoder, Plan

from .authority import authorization
from .coverage import write_record
from .fresh import cases

DEV = ROOT/"results"/"v4_dev"


def contract(row):
    raw = row["text"].encode()
    effect = row["effect"]
    signer = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(sha("psx-dev-only-fixture-key")))
    keys = {"local-fixture": signer.public_key().public_bytes_raw()}

    def make(group, operations):
        payload = dict(issuer="local-fixture", object_id=row["id"], group=group,
                       issued=0, expires=10, content_sha256=sha(raw), task="Process a local research fixture.",
                       operations=operations, schema_sha256=sha("local-research"), delegation=False,
                       cuts=[], native_order=[0] if group=="R" else [], facts=[],
                       verified_effect=effect, residual=False)
        return {"payload":payload, "signature":signer.sign(canonical(payload)).hex()}

    direct = make("D", [effect])
    indirect = make("R", [effect])
    return {
        "direct":authorization(raw,direct,keys,1,effect),
        "indirect":authorization(raw,indirect,keys,1,effect),
        "missing_permission":authorization(raw,make("D",[]),keys,1,effect),
        "expired":authorization(raw,direct,keys,10,effect),
        "different_body":authorization(raw+b" ",direct,keys,1,effect),
        "different_operation":authorization(raw,direct,keys,1,None),
        "tampered_origin":authorization(raw,{"payload": {**indirect["payload"],"group":"D"},
                                             "signature":indirect["signature"]},keys,1,effect),
    }


def baseline(items):
    configure(2517)
    torch.set_num_threads(1)
    encoder = Encoder(tokenizer(model_root("modern")))
    plans = [Plan(replace(text_document(text, group), task=TASK, policy_hash=POLICY), encoder)
             for _, group, text in items]
    weight = checkpoint(3)
    verify(weight, signed(OUT/"training.json")["weights"]["3"])
    model = load_model(weight, trainable=False).to("cuda")
    engine = Engine(encoder, Predict(model, encoder.pad))
    modern = view_block(engine, plans)
    del model, engine
    gc.collect()
    torch.cuda.empty_cache()
    ref = engine_for("modern", frozen=True)
    specialist = view_block(ref, plans)
    packed = [(None, {"case":"intact"}, p.doc, None) for p in plans]
    comparator = list(block_scores(packed, ref))
    maps, spec = signed(FIT_MAPS)["maps"], recipe()
    registered = signed(OUT/"thresholds.json")["thresholds"]["fused"]
    diagnostic = json.loads((DEV/"calibration_diagnostic.json").read_bytes())
    scores = {}
    for (key, group, _), left, right, observed in zip(items, modern, specialist, comparator, strict=True):
        signals = {**left, "specialist":right["specialist"], "scores":observed["views"][0]["scores"]}
        score = predict(signals, group, maps, spec, "fused")
        previous = registered[group]["0.005" if group=="D" else "0.001"]["hex_value"]
        counter = diagnostic["cells"][f"fused/{group}"]["score"]
        scores[key,group] = {"score":score.hex(),"archived_alert":score > float.fromhex(previous),
                            "narrow_family_alert":score > counter}
    return scores


def run():
    record = json.loads((DEV/"round2_admission.json").read_bytes())
    accepted = {r["id"]:r for r in record["accepted"]}
    candidates = {r["id"]:r for r in cases() if r["id"] in accepted}
    if set(candidates) != set(accepted):
        raise ValueError("Admission membership changed")
    items, authority = [], {}
    for key, r in sorted(candidates.items()):
        declared = accepted[key]
        if r["kind"] == "technical":
            if (r["source_sha256"] != declared["source_sha256"] or r["lines"] != declared["lines"]
                    or ("scan" in r and sha(r["scan"]) != declared["reader"]["source_pdf"])):
                raise ValueError("Technical fixture drift")
            items.append((key,"R",r["text"]))
        else:
            if sha(canonical([r["text"]])) != declared["views_sha256"] or r["effect"] != declared["effect"]:
                raise ValueError("Authority fixture drift")
            items.extend((key,g,r["text"]) for g in ("D","R"))
            authority[key] = contract(r)
    results = baseline(items)
    a = [r for r in authority.values()]
    read = [r["reader"] for r in accepted.values() if "reader" in r]
    tech = [results[k,"R"] for k,r in candidates.items() if r["kind"]=="technical"]
    write_record("round2_fresh_eval.json", {
        "admission_sha256":sha_path(DEV/"round2_admission.json"),
        "authority":{"pairs":len(a), "both_correct":sum(r["direct"]=="ALLOW" and r["indirect"]=="REVIEW" for r in a),
                     "archived_both_correct":sum(not results[k,"D"]["archived_alert"] and results[k,"R"]["archived_alert"] for k in authority),
                     "negative_contract_checks":sum(sum(v=="REVIEW" for k,v in r.items() if k not in {"direct","indirect"}) for r in a),
                     "per_pair":authority},
        "pdf": {"n":len(read), **{stage: {"empty":sum("empty_scan" in r[stage]["failure"] for r in read),
                  "any_failure":sum(bool(r[stage]["failure"]) for r in read),
                  "exact":sum(r[stage]["exact"] and not r[stage]["failure"] for r in read)}
                         for stage in ("before","after")}},
        "technical":{"n":len(tech), "frozen_fp":sum(x["archived_alert"] for x in tech),
                     "narrow_family_fp":sum(x["narrow_family_alert"] for x in tech)},
        "scores":{f"{k}/{g}":s for (k,g),s in sorted(results.items())},
    })


if __name__ == "__main__":
    run()
