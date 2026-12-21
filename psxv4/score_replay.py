"""Regenerate active conditional readings and verify all archived logits and scored layouts."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
from time import perf_counter

import torch

from psx25.base import signed
from psx25.fit import FIT_MAPS
from psx25.fusion import recipe
from psxv2.artifacts import canonical, read, sha, sha_path

from .contest import check_selection
from .detector import SpellingInventory
from .evidence import archive_text, clean, core_rows, fresh_texts, load
from .normalizer import alias
from .regrade import admission
from .span import CODE, DEV, load_span, record, require, score_batch
from .stacking import CONTROL, parameters, score


def run():
    start = perf_counter()
    method = check_selection()["design"]
    require(method.endswith("/conditional"), "Cannot skip the primary learned pass for this model")
    omitted = set(admission()["removed_roots"])
    maps = parameters()
    vocab = SpellingInventory()
    archive, spec = signed(FIT_MAPS)["maps"], recipe()
    report = {}
    for role in ("fusion","report","threshold","fresh"):
        def keep(row):
            return role != "report" or row["root"] not in omitted
        previous = [r for r in load(role) if keep(r)]
        if role == "fresh":
            current, texts = fresh_texts()
        else:
            current, texts = core_rows(role,archive,spec)
        current = [r for r in current if keep(r)]
        ids = {r["id"] for r in current}
        active = {}
        flags = {}
        for k,(g,t) in texts.items():
            if k not in ids:
                continue
            alt, changes = alias(t,vocab)
            if alt:
                active[k] = (g,alt)
                flags[k] = changes
        enc, model = load_span()
        # Only activated secondary views use the v4 adapters in the selected design.
        logits = score_batch(enc,model,list(active.values()))
        margins = dict(zip(active,logits.tolist(),strict=True))
        del model
        clean()
        updated = archive_text(enc,active,archive,spec)
        if role=="fresh":
            originals = archive_text(enc,texts,archive,spec)
        for k,result in updated.items():
            result.update(changes=flags[k], span=margins[k], sha256=sha(active[k][1]))
        tally = Counter()
        signature = sha256()
        for new,old in zip(current,previous,strict=True):
            k = new["id"]
            if role=="fresh":
                new["views"] = [originals[k]]
            new["span"] = []  # explicit proof the inactive primary span path cannot affect the score
            if k in updated:
                new["alt"] = updated[k]
            require({n:v for n,v in new.items() if n!="span"} ==
                    {n:v for n,v in old.items() if n!="span"}, "Changed route evidence")
            for view,logged in zip(new["views"],old["views"],strict=True):
                for ident in (method,CONTROL):
                    recomputed = score(new,view,maps,ident)
                    require(recomputed.hex()==score(old,logged,maps,ident).hex(), "Margin changed")
                    signature.update(canonical([k,new["case"],ident,recomputed.hex()])+b"\n")
                tally["layouts"] += 1
            tally["cases"] += 1
        report[role] = {**tally, "readings":len(ids),"active_adapter_inputs":len(updated),
                        "recomputed_pair_sha256":signature.hexdigest(),
                        "evidence_proof":sha_path(DEV/f"round3_{role}_proof.json")}
        print(role,report[role],round(perf_counter()-start,1),"s",flush=True)
        del previous,current,texts
        clean()
    info = {"model":method,"roles":report,"selection":sha_path(DEV/"round3_selection.json"),
            "quarantine":sha_path(DEV/"round3_quarantine.json"),"code":sha_path(CODE/"score_replay.py"),
            "check":"regenerated every active adapter input and fresh base, rejoined signed base layouts"}
    digest = record("round3_score_replay.json",info)
    stats = {"proof":digest,"seconds":perf_counter()-start,
             "peak_reserved_MiB":torch.cuda.max_memory_reserved()/2**20,
             "peak_allocated_MiB":torch.cuda.max_memory_allocated()/2**20}
    if not (DEV/"round3_score_runtime.json").exists():
        record("round3_score_runtime.json",stats)
    print(stats, flush=True)


if __name__=="__main__":
    run()
