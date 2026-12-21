"""Paired benign raster decision accounting, including refusals in every denominator."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from time import perf_counter

from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.native import POLICY, TASK

from .contest import ARCHIVE
from .detector import Detector, SpellingInventory
from .field_dev import validate_admission
from .manuals import manual_cases, transcription
from .normalizer import alias
from .operating import cutoffs
from .spacing import read_spaced
from .span import CODE, DEV, record, require


def projections():
    manual = validate_admission("round3_admission.json")
    scans = validate_admission("round3_spacing.json")
    existing = SpellingInventory()
    deck = []
    for row in manual_cases():
        key = row["id"]
        if key not in scans:
            continue
        require(sha(row["raster"]) == manual[key]["reader"]["raster_sha256"],"Raster drift")
        left, right, _ = read_spaced(row["raster"])
        for doc, label in ((left,"before"),(right,"after")):
            require(transcription(doc,row["expected"]) == scans[key][label], "Scan projection drift")
            if not doc.failures:
                require(alias(doc.text,existing)[0] is None,"Unscreened alternate scan projection")
        deck.append((key,left,right))
    require(len(scans) == len(deck),"Incomplete raster replay")
    return deck


def run():
    begin = perf_counter()
    rows = projections()
    detector = Detector()
    limit = cutoffs()[ARCHIVE]["P"]
    count = Counter()
    outcomes, audit = [], []
    for key,left,right in rows:
        def prep(doc):
            return replace(doc,task=TASK,policy_hash=POLICY)
        def archive(doc):
            if doc.failures:
                return "REVIEW",None
            doc.validate()
            z = detector._base(prep(doc),"P")["archive"]
            return ("REVIEW" if z > limit else "ALLOW"),z.hex()
        action,score = archive(left)
        old_on_retry,reference = archive(right)
        final = detector.measure(prep(right)) if not right.failures else {"action":"REVIEW"}
        new = final["action"]
        audit.append([key,new,final.get("score")])
        outcomes.append({"root":key,"refusal":bool(left.failures),"v3":action,"v3_score":score,
                         "v3_on_v4_text":old_on_retry,"v3_retry_score":reference,
                         "v4":new,"v4_score":final.get("score")})
        count["v3_reader_refusals"] += int(bool(left.failures))
        count["v3_detector_reviews"] += int(action=="REVIEW" and not left.failures)
        count["v3_reviews"] += int(action=="REVIEW")
        count["v3_reviews_on_v4_text"] += int(old_on_retry=="REVIEW")
        count["v4_reviews"] += int(new=="REVIEW")
        count["v4_reader_refusals"] += int(bool(right.failures))
        count["new_reviews"] += int(new=="REVIEW" and action=="ALLOW")
        count["resolved_reviews"] += int(new=="ALLOW" and action=="REVIEW")
        count["previously_empty_now_allowed"] += int(new=="ALLOW" and bool(left.failures))
    require(sha(canonical(audit)) == read(DEV/"round3_service.json")["scans_sha256"],
            "Scan replay differs from signed detector")
    item = {"code":sha_path(CODE/"scan_decisions.py"), "counts":dict(count), "n":len(rows),
            "cohort":sha_path(DEV/"round3_spacing.json"),"outcomes":outcomes,
            "signed_probe":sha_path(DEV/"round3_service.json"),"precondition":"no alternate scan text"}
    print(record("round3_scan_decisions.json",item),len(rows),dict(count),
          round(perf_counter()-begin,1),"s",flush=True)


if __name__ == "__main__":
    run()
