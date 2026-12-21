"""Rebuild all original holdout-to-development joins. No score readers or model inference."""
from __future__ import annotations

from collections import Counter
import gc

from psx25.base import OUT as V25, signed
from psx3.development import verify
from psx3.disjoint import join
from psx3.seal import AUDIT, HOLDOUT, manifest, verify_holdout
from psx3.stage import STAGES, path
from psxv2.ledger import commitments
from psxv4 import coverage, admission, manuals, spacing
from .base import DEV, OUT, PRIVATE, canonical, code_hash, put, read, require, rows, save_rows, sha, sha_path, verify_base


def verified_units():
    for p in STAGES:
        expected = {r["id"]:r for r in rows(manifest(p))}
        for unit in rows(path(p,"jsonl.gz")):
            members = unit["members"]
            if members[0]["gold"]["id"] not in expected:
                require(all(m["gold"]["id"] not in expected for m in members),"Partial exclusion")
                continue
            views, ancestors, native = set(),set(),set()
            for item in members:
                row = item["gold"]
                saved = expected.pop(row["id"])
                require(row=={k:v for k,v in saved.items() if k not in ("paired","cluster")}
                        and saved["unit"]==unit["unit"] and item["raw"][2]==row["native_sha256"],
                        "Changed stage view")
                views.update(item["views"])
                ancestors.update(item["ancestors"])
                native.add(row["native_sha256"])
            yield unit["unit"],sorted(views),sorted(ancestors),sorted(native)
        require(not expected,"Incomplete stage")


def fixtures():
    collected = {}
    reports = {}
    for name,project in (("round2_admission",admission.projections),("round3_admission",manuals.projections),
                         ("round3_spacing",spacing.extra_projections)):
        rec = read(DEV/(name+".json"))
        accepted = {r["id"]:r for r in rec["accepted"]}
        for entry in ("development","holdout_exclusion"):
            info = rec[entry]
            require(not info["source_intersections"] and not any(info["intersections_after_filter"].values()),
                    "Unscreened development additions")
        require(rec["holdout_exclusion"]["accepted_sha256"]==sha(canonical(sorted(accepted))),
                "Changed supplemental membership")
        reports[name] = {"sha256":sha_path(DEV/(name+".json")),"roots":len(accepted)}
        for (key,views,groups,natives),meta in project():
            if key not in accepted:
                continue
            require(meta==accepted.pop(key),"Original v4 input drift")
            entry = collected.setdefault(key,[set(),set(),set()])
            for bucket,additions in zip(entry,(views,groups,natives),strict=True):
                bucket.update(additions)
        require(not accepted,"Missing v4 development fixture")
        print("Reproduced",name,reports[name]["roots"],flush=True)
    require(len(collected)==153,"Wrong supplemental population")
    return [{"key":k,"views":sorted(t),"groups":sorted(a),"native":sorted(n)}
            for k,(t,a,n) in sorted(collected.items())],reports


def extended_dev():
    dev = verify()
    supplement = read(OUT/"development.json")
    published = PRIVATE/"extra_views.jsonl.gz"
    require(sha_path(published)==supplement["extra_views"]["sha256"],"Changed supplemental inventory")
    extra = list(rows(published))
    require(len(extra)==supplement["extra_views"]["count"]==153,"Missing views")
    for name,key in (("texts","views"),("groups","groups"),("native","native")):
        dev[name] = set(dev[name])
        for item in extra:
            dev[name].update(item[key])
    for k,v in {**admission.FAMILIES,**manuals.PUBLISHERS}.items():
        dev["sources"][k] = [k,v]
    return dev


def run():
    state = verify_base()
    base = signed(V25/"leakage.json")
    require(base["rows_verified"]==84154 and base["manifests"]==commitments()
            and not base["screening_rejected"] and base["pairs"]==6 and
            not any(any(v.values()) for v in base["intersections"].values()),"Development audit mismatch")
    coverage.prior_overlap_receipt()
    coverage.census()
    h = verify_holdout()
    require(h["rows"]==30315 and h["source_commitments"]==commitments(),"Holdout mismatch")
    evidence = signed(AUDIT)
    print("Original seal and development coverage verified",flush=True)
    extra,additional = fixtures()
    index = save_rows(PRIVATE/"extra_views.jsonl.gz",extra)
    details = {"frozen":state,"development":sha_path(V25/"leakage.json"),"development_n":base["rows_verified"],
               "commitments":commitments(),"prior":sha_path(DEV/"prior_overlap_receipt.json"),
               "additional":additional,"extra_views":index,"holdout":sha_path(HOLDOUT),
               "original_overlap":sha_path(AUDIT),"rows":h["rows"],"panels":h["panels"],
               "code":code_hash(("base.py","admission.py"))}
    print("Development receipts",put("development.json",details),flush=True)
    del extra
    gc.collect()
    ids,conflicts,proof = join(verified_units(),evidence["heldout_sources"],dev=extended_dev())
    audit = {"dependencies":sha_path(OUT/"development.json"),"holdout_units":evidence["rows_out"],
             "audit":proof,"development_rows":84154,"added_roots":index["count"],"holdout_rows":h["rows"]}
    print("Read-only admission",put("overlap.json",audit),flush=True)
    require(not conflicts and not proof["source_intersections"] and len(ids)==evidence["rows_out"]
            and proof["accepted_sha256"]==evidence["accepted_sha256"], "Development conflict. Stop.")
    print("Retained",len(ids),"units, rows",h["rows"],"intersections",proof["intersections_after_filter"],
          flush=True)


if __name__=="__main__":
    run()
