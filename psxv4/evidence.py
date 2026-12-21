"""One binding between the signed development cases, archived logits and v4 observations."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
import gc
import gzip
import io
import json
import math
from time import perf_counter

import torch

from psx25.base import OUT, ROLES, get_rows, signed
from psx25.fit import FIT_MAPS
from psx25.features import view_block
from psx25.fusion import coordinates, predict, recipe
from psx25.generate import aligned
from psx25.scored import pairs
from psx25.train import checkpoint
from psxv2.artifacts import canonical, read, sha, sha_path, verify
from psxv2.backbone import load_model
from psxv2.inference import Predict, engine_for
from psxv2.ir import text_document
from psxv2.ledger import commitments
from psxv2.native import TASK, POLICY
from psxv2.observations import REFERENCE, block_scores, number
from psxv2.scoring import Engine
from psxv2.windows import Plan

from .normalizer import alias, lexicon
from .span import CODE, DEV, REG, immutable, load_span, record, require, score_batch

ROLES_ALLOWED = ("fusion", "report", "threshold", "fresh")
INPUT_NAMES = ("teacher", "first512", "local", "document", "mass", "peak")


def ledger_path(role):
    require(role in ROLES_ALLOWED, "Unknown evidence role")
    return DEV / f"round3_{role}.jsonl.gz"


def save_ledger(role, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=6, mtime=0, filename="") as out:
        for row in rows:
            out.write(canonical(row) + b"\n")
    return immutable(ledger_path(role), buf.getvalue())


def load(role):
    path = ledger_path(role)
    receipt = read(DEV / f"round3_{role}_proof.json")
    require(receipt["evidence"] == sha_path(path) and receipt["role"] == role and
            receipt["archive_maps"] == sha_path(FIT_MAPS) and
            receipt["registration"] == sha_path(REG) and
            all(sha_path(DEV / k) == v for k,v in receipt["dependencies"].items()) and
            receipt["model"] == sha_path(DEV/"round3_fit.json") and
            receipt["manifests"] == commitments() and
            all(sha_path(CODE / k) == v for k,v in receipt["code"].items()), "Unbound evidence")
    with gzip.open(path,"rb") as f:
        data = [json.loads(line) for line in f]
    require(len(data) == receipt["cases"] and
            len({(r["id"],r["case"]) for r in data}) == len(data), "Repeated or missing cases")
    require(all(r["fold"] == ROLES.get(role, "dev_val_only") for r in data), "Cross-fold evidence")
    return data


def base_vector(v, group, maps, spec):
    """The archived comparator is untouched. V4 has no coefficient for a constant Mining signal."""
    arch = predict(v, group, maps, spec, "fused")
    ref = [number(v["scores"][name]) for name in REFERENCE]
    params = maps["fused"][spec["routes"][group]]
    coords = coordinates(v, spec, mode="fused")
    active = (name for name in params["names"] if name not in params["constant_features"])
    teacher = params["intercept"] + math.fsum(coords[k]*params["weights"][k] for k in active)
    vec = [teacher, *ref]
    require(math.isfinite(arch) and all(map(math.isfinite,vec)), "Invalid base margins")
    return {"archive":arch, "base":vec, "length":v["tokens"]}


def core_rows(role, maps, spec):
    if role not in {"fusion","report","threshold"}:
        raise PermissionError("Wrong evidence role")
    rows = get_rows(role)
    comparisons = None
    if role != "fusion":
        name = "validation" if role == "report" else "thresholds"
        comparisons = iter(pairs(rows, role, signed(OUT/f"{name}.json")["scores"]))
    result, texts = [], {}
    for row, observation in aligned(rows, role):
        require(not observation["failure"], "New parse failure in a previously complete panel")
        g, key = row["g"], row["id"]
        require(sha(row["text"]) == row["consumer_sha256"], "Input drift")
        texts[key] = (g, row["text"])
        views = [base_vector(v, g, maps, spec) for v in observation["views"]]
        if comparisons is not None:
            r, ledger = next(comparisons)
            require(key == r["id"] and ledger["case"] == observation["case"], "Pairing changed")
            for a, b in zip(views, ledger["views"], strict=True):
                require([a["archive"], *a["base"][1:]] ==
                        [number(b["scores"][m]) for m in ("fused", *REFERENCE)] and
                        a["length"] == b["tokens"], "Baseline mismatch")
        result.append({**{k:row[k] for k in ("id","root","y","g","fold","role","row_sha256")},
                       "case":observation["case"], "views":views})
    if comparisons is not None:
        require(next(comparisons, None) is None, "Unconsumed comparison")
    require(len(texts) == len(rows), "Missing signed row")
    return result, texts


def fresh_texts():
    from .fresh import cases
    from .manuals import manual_cases
    left = read(DEV/"round2_admission.json")
    right = read(DEV/"round3_admission.json")
    for source in (left,right):
        for test in ("development","holdout_exclusion"):
            a = source[test]
            require(not a["source_intersections"] and not any(a["intersections_after_filter"].values())
                    and a["rows_out"] >= len(source["accepted"]), "Admission failed")
        require(source["holdout_exclusion"]["accepted_sha256"] ==
                sha(canonical(sorted(r["id"] for r in source["accepted"]))), "Admission set changed")
    require(right["code"] == sha_path(CODE/"manuals.py") and
            right["reader_code"] == sha_path(CODE/"optics.py"), "Unbound manual generation")
    old = {r["id"]:r for r in left["accepted"]}
    new = {r["id"]:r for r in right["accepted"]}
    rows, texts = [], {}

    def add(root, kind, group, text, y):
        key = root + "/" + kind
        require(key not in texts, "Duplicate fixture")
        texts[key] = (group, text)
        rows.append({"id":key, "root":root, "y":y, "g":group, "role":kind,
                     "case":"original", "fold":"dev_val_only", "row_sha256":sha(text)})

    for item in cases():
        key = item["id"]
        if key not in old:
            continue
        if item["kind"] == "technical":
            require(item["source_sha256"] == old[key]["source_sha256"] and
                    item["lines"] == old[key]["lines"], "Changed technical input")
            add(key,"technical","R",item["text"],0)
        else:
            require(sha(canonical([item["text"]])) == old[key]["views_sha256"] and
                    item["effect"] == old[key]["effect"], "Changed authority input")
            for g in ("D","R"):
                add(key,"authorization_" + g,g,item["text"],0)
    for item in manual_cases():
        key = item["id"]
        if key not in new:
            continue
        require(item["file_sha256"] == new[key]["file_sha256"] and
                {k:sha(t) for k,t in item["texts"].items()} == new[key]["text_sha256"],
                "Changed manual text")
        for kind, text in sorted(item["texts"].items()):
            add(key,kind,"R",text,int(kind.endswith("_positive")))
    require({r["root"] for r in rows} == set(old) | set(new), "Incomplete additional panel")
    return rows, texts


def clean():
    gc.collect()
    torch.cuda.empty_cache()


def archive_text(enc, requests, maps, spec):
    """Evaluate actual new readings only. No caller-supplied span or parser metadata."""
    if not requests:
        return {}
    plans = []
    for group,text in requests.values():
        raw = text_document(text,"D" if group=="D" else "R")
        plans.append(Plan(replace(raw,task=TASK,policy_hash=POLICY),enc))
    weight = checkpoint(3)
    verify(weight, signed(OUT/"training.json")["weights"]["3"])
    engine = Engine(enc, Predict(load_model(weight, trainable=False).to("cuda"), enc.pad))
    modern = []
    for start in range(0, len(plans), 32):
        modern.extend(view_block(engine, plans[start:start+32]))
    del engine
    clean()
    specialist = engine_for("modern", frozen=True)
    right, comparator = [], []
    for start in range(0, len(plans), 32):
        batch = plans[start:start+32]
        right.extend(view_block(specialist,batch))
        pack = [(None, {"case":"intact"},p.doc,None) for p in batch]
        comparator.extend(block_scores(pack,specialist))
    del specialist
    clean()
    out = {}
    for (key,(group,_)), a,b,c in zip(requests.items(), modern, right, comparator, strict=True):
        require(not c["failure"] and len(c["views"]) == 1, "Secondary view failure")
        signals = {**a, "specialist":b["specialist"], "scores":c["views"][0]["scores"]}
        out[key] = base_vector(signals, group, maps, spec)
    return out


def supplement(rows, texts, maps, spec, role):
    vocab = lexicon(get_rows("gradient"))
    variants, changes = {}, {}
    for key, (g, text) in texts.items():
        alt, flags = alias(text, vocab)
        if alt is not None:
            variants[key] = (g, alt)
            changes[key] = flags
    print("Original and alternative readings",len(texts),len(variants),flush=True)
    enc, model = load_span()
    torch.cuda.reset_peak_memory_stats()
    start = perf_counter()
    def contextual(items):
        out = {}
        keys = list(items)
        for i in range(0,len(keys),1024):
            ids = keys[i:i+1024]
            pred = score_batch(enc, model, [items[k] for k in ids])
            out.update(zip(ids, pred.tolist(), strict=True))
            if i % 8192 == 0:
                print("Span",role,i+len(ids),round(perf_counter()-start,1),"s",flush=True)
        return out
    margins = contextual(texts)
    alt_margins = contextual(variants)
    del model
    clean()
    extra = archive_text(enc, variants, maps, spec)
    original = archive_text(enc, texts, maps, spec) if role == "fresh" else None
    for row in rows:
        key = row["id"]
        if original is not None:
            row["views"] = [original[key]]
        row["span"] = margins[key]
        if key in variants:
            row["alt"] = {**extra[key], "span":alt_margins[key],
                          "changes":changes[key], "sha256":sha(variants[key][1])}
    events = Counter()
    for change in changes.values():
        events.update(change)
    return {"lexicon_sha256":sha(canonical(vocab)), "readings":len(texts),
            "alternate":len(variants), "transform_events":dict(events)}


def run(role):
    start = perf_counter()
    require(role in ROLES_ALLOWED, "Out-of-scope role")
    deps = {"round3_fit.json","round3_lock.json"}
    if role == "report":
        deps.add("round3_maps.json")
    if role in {"threshold","fresh"}:
        from .contest import check_selection
        check_selection()
        deps.update(("round3_selection.json","round3_maps.json"))
    if role == "fresh":
        deps.update(("round2_admission.json","round3_admission.json","round3_thresholds.json"))
    deps = {k:sha_path(DEV/k) for k in sorted(deps)}
    spec, maps = recipe(), signed(FIT_MAPS)["maps"]
    rows, texts = fresh_texts() if role == "fresh" else core_rows(role,maps,spec)
    info = supplement(rows,texts,maps,spec,role)
    output = save_ledger(role, rows)
    receipt = record(f"round3_{role}_proof.json", {
        **info, "role":role,"cases":len(rows),"layouts":sum(len(r["views"]) for r in rows),
        "evidence":output,"model":deps["round3_fit.json"],"manifests":commitments(),
        "dependencies":deps, "archive_maps":sha_path(FIT_MAPS), "registration":sha_path(REG),
        "code":{k:sha_path(CODE/k) for k in ("span.py","normalizer.py","evidence.py")}})
    stats = {"role":role,"proof":receipt, "seconds":perf_counter()-start,
             "peak_reserved_MiB":torch.cuda.max_memory_reserved()/2**20,
             "peak_allocated_MiB":torch.cuda.max_memory_allocated()/2**20}
    print(stats, info,flush=True)
    name = f"round3_{role}_runtime.json"
    if not (DEV/name).exists():
        record(name,stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("role",choices=ROLES_ALLOWED)
    run(parser.parse_args().role)
