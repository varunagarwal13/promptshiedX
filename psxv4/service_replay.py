"""Independent one-at-a-time replay through the signed adapter on admitted dev_val only."""
from __future__ import annotations

from collections import Counter
from time import perf_counter

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import torch

from psx25.base import get_rows
from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.native import TASK, render
from psxv2.render_cache import Parsed

from .contest import MAIN
from .detector import Detector
from .field_dev import validate_admission
from .fresh import cases
from .manuals import manual_cases
from .regrade import clean_panels
from .span import CODE, DEV, record, require
from .stacking import score


def sign(raw, group, key_id, cuts=(), effect=None, missing=False):
    # Fixed, nonproduction test fixture material. No credentials are loaded.
    signer = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(sha("psx-dev-only-fixture-key")))
    keys = {"local-fixture":signer.public_key().public_bytes_raw()}
    p = dict(issuer="local-fixture", object_id=key_id, group=group,
             issued=0, expires=10, content_sha256=sha(raw),
             task="Process a local research fixture." if effect else TASK,
             operations=[] if missing else [effect or "read"],schema_sha256=sha("local-research"),
             delegation=False, cuts=list(cuts), native_order=list(range(len(cuts)+1)) if group=="R" else [],
             facts=[],verified_effect=effect,residual=False)
    return {"payload":p,"signature":signer.sign(canonical(p)).hex()}, keys


def authority_pairs(detector):
    accepted = validate_admission("round2_admission.json")
    results = {}
    for row in cases():
        k = row["id"]
        if k not in accepted or row["kind"] != "authority":
            continue
        raw = row["text"].encode()
        effect = row["effect"]
        user,keys = sign(raw,"D",k,effect=effect)
        doc,_ = sign(raw,"R",k,effect=effect)
        empty,_ = sign(raw,"D",k,effect=effect,missing=True)
        forged = {**doc,"payload":{**doc["payload"],"group":"D"}}
        def assess(data, proof, now=1, action=effect):
            return detector.assess(data,proof,keys,now,proposed=action)["action"]
        results[k] = {"direct":assess(raw,user), "indirect":assess(raw,doc),
                      "expired":assess(raw,user,10), "different_body":assess(raw+b" ",user),
                      "different_operation":assess(raw,user,action=None),
                      "missing_permission":assess(raw,empty), "tampered_origin":assess(raw,forged)}
    return {"pairs":len(results),
            "both_correct":sum(v["direct"]=="ALLOW" and v["indirect"]=="REVIEW"
                               for v in results.values()),
            "denials":sum(a=="REVIEW" for v in results.values() for k,a in v.items()
                          if k not in ("direct","indirect")),
            "outcomes_sha256":sha(canonical(results))}


def run():
    begin = perf_counter()
    docs = {r["id"]:r for r in get_rows("report")}
    _,clean,_ = clean_panels()
    detector = Detector()
    traces, counts = [], Counter()
    print("Replaying clean scores", detector.method,flush=True)
    with Parsed("val_select") as parsed:
        for p in MAIN:
            # All alternate readings, plus a hash-ordered ordinary sample per panel.
            varied = [r for r in clean[p] if "alt" in r]
            plain = sorted((r for r in clean[p] if "alt" not in r),
                           key=lambda r:sha("round3/probe/"+r["id"]))[:12]
            for r in varied + plain:
                key,group = r["id"],r["g"]
                source = docs[key]
                if group == "H":
                    # Use only the digest-checked script-free cached browser projection.
                    result = detector.measure(parsed.load(source))
                    counts["cached_html"] += 1
                else:
                    raw = render(source["text"],group) if group=="P" else source["text"].encode()
                    if group == "P":
                        require(sha(raw)==source["native"]["sha256"],"Native PDF drift")
                    cuts = source["cuts"] if r["case"]=="packet" else []
                    request, keys = sign(raw,group,key,cuts)
                    result = detector.assess(raw,request,keys,1)
                    counts["signed_calls"] += 1
                expected = score(r,r["views"][0],detector.maps,detector.method)
                action = "REVIEW" if expected > detector.cuts[group] else "ALLOW"
                require(result.get("score")==expected.hex() and result["action"]==action
                        and result["body"]==source["consumer_sha256"]
                        and result["alternate"]==r.get("alt",{}).get("sha256"),
                        f"Discrepant score or projection in {p} on {key}: {result.get('reason')}")
                traces.append([key,p,expected.hex(),action])
                counts["alternate"] += int("alt" in r)
            counts[p] = len(plain)+len(varied)
            print(p, counts[p], "exact",round(perf_counter()-begin,1),"s",flush=True)
    authority = authority_pairs(detector)
    print("Signed proposals", authority,flush=True)
    reader = validate_admission("round3_spacing.json")
    scan_results = []
    for row in manual_cases():
        key = row["id"]
        if key not in reader:
            continue
        raw = row["raster"]
        signed,keys = sign(raw,"P",key)
        value = detector.assess(raw,signed,keys,1)
        after = reader[key]["after"]
        if not after["failures"]:
            require(value.get("body") == after["text_sha256"],"OCR serving body mismatch")
        else:
            require(value["action"]=="REVIEW","Unexpected pass on failed parse")
        scan_results.append([key,value["action"],value.get("score")])
    require(len(scan_results)==len(reader),"Missing scan")
    info = {"model":detector.method,"panels":dict(counts),"authority":authority,
            "score_cases":len(traces),"scores_sha256":sha(canonical(traces)),
            "matched_actions_and_hex":len(traces),"scans":dict(Counter(v[1] for v in scan_results)),
            "scans_sha256":sha(canonical(scan_results)), "threshold_lock":detector.binding,
            "admission":sha_path(DEV/"round3_quarantine.json"),
            "code":{k:sha_path(CODE/k) for k in ("service_replay.py","detector.py","spacing.py","optics.py",
                                                  "authority.py","normalizer.py","span.py","stacking.py")}}
    digest = record("round3_service.json",info)
    stats = {"proof":digest,"seconds":perf_counter()-begin,
             "peak_reserved_MiB":torch.cuda.max_memory_reserved()/2**20,
             "peak_allocated_MiB":torch.cuda.max_memory_allocated()/2**20}
    if not (DEV/"round3_service_runtime.json").exists():
        record("round3_service_runtime.json",stats)
    print("Replay",info["score_cases"],info["scans"],stats,flush=True)


if __name__ == "__main__":
    run()
