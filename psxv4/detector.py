"""Local read-only development detector. No LLM, tool execution, uploads or automatic edits."""
from __future__ import annotations

from dataclasses import replace
from threading import RLock

from cryptography.exceptions import InvalidSignature
from psx25.base import OUT, signed
from psx25.features import view_block
from psx25.fit import FIT_MAPS
from psx25.fusion import recipe
from psx25.train import checkpoint
from psxv2.artifacts import canonical, read, sha, sha_path, verify
from psxv2.backbone import load_model
from psxv2.gateway import decode, verify_request
from psxv2.inference import Predict, engine_for
from psxv2.ir import text_document
from psxv2.native import TASK, POLICY
from psxv2.observations import REFERENCE, common_reference
from psxv2.scoring import Engine
from psxv2.windows import Plan

from .authority import authorization
from .contest import check_selection
from .evidence import base_vector
from .normalizer import alias
from .operating import cutoffs
from .span import DEV, load_span, require, score_batch
from .stacking import margin, parameters


class SpellingInventory:
    """Membership only, generated from Train. Do not open labeled rows in the serving path."""
    def __init__(self):
        path = DEV/"round3_vocabulary.bin"
        proof = read(DEV/"round3_vocabulary.json")
        require(proof["lexicon"] == read(DEV/"round3_fusion_proof.json")["lexicon_sha256"]
                and proof["sha256"] == sha_path(path), "Invalid Train vocabulary")
        raw = path.read_bytes()
        self.hashes = frozenset(raw[i:i+32] for i in range(0,len(raw),32))
        require(len(raw) == len(self.hashes)*32 == proof["size"]*32, "Invalid vocabulary size")

    def __contains__(self, word):
        return bytes.fromhex(sha(word)) in self.hashes


class Detector:
    """Score signed read-only tasks. A positive score or invalid request yields REVIEW."""
    def __init__(self):
        self.lock = RLock()
        self.method = check_selection()["design"]
        self.maps = parameters()
        self.cuts = cutoffs()[self.method]
        self.vocab = SpellingInventory()
        self.enc, self.model = load_span()
        w = checkpoint(3)
        verify(w,signed(OUT/"training.json")["weights"]["3"])
        self.original = Engine(self.enc,Predict(load_model(w,trainable=False).to("cuda"), self.enc.pad))
        self.reference = engine_for("modern", frozen=True)
        self.archive = signed(FIT_MAPS)["maps"]
        self.spec = recipe()
        self.binding = sha_path(DEV/"round3_thresholds.json")

    def _base(self, doc, group):
        plan = Plan(doc,self.enc)
        own, = view_block(self.original,[plan])
        other, = view_block(self.reference,[plan])
        first, = self.reference.native([doc])
        (local,_), = common_reference(self.reference,[plan])
        signals = {**own, "specialist":other["specialist"],
                   "scores":dict(zip(REFERENCE,(float(first).hex(),float(local).hex()),strict=True))}
        return base_vector(signals,group,self.archive,self.spec)

    def measure(self, doc):
        """Internal scoring of a previously verified IR. No raw user parameters or labels."""
        doc.validate()
        require(doc.task == TASK and not doc.views.get("signed_delegation"), "Outside task scope")
        with self.lock:
            group = doc.group
            primary = self._base(doc,group)
            other, flags = alias(doc.text,self.vocab)
            need_raw = not self.method.endswith("/conditional")
            requests = [(group,doc.text)] if need_raw else []
            if other and not self.method.endswith("/raw"):
                requests.append((group,other))
            predictions = iter(score_batch(self.enc,self.model,requests).tolist() if requests else [])
            main = next(predictions) if need_raw else []
            alt = None
            if other and not self.method.endswith("/raw"):
                exposed = replace(text_document(other,"D" if group=="D" else "R"),
                                  task=TASK, policy_hash=POLICY)
                alt = {**self._base(exposed,group), "span":next(predictions)}
            value = margin(group,primary["base"],main,alt,self.maps,self.method)
            return {"action":"REVIEW" if value > self.cuts[group] else "ALLOW",
                    "group":group, "score":value.hex(),"cut":self.cuts[group].hex(),
                    "body":doc.digest, "evidence":sha(canonical(doc.evidence())),
                    "threshold_lock":self.binding,"alternate":sha(other) if alt else None,
                    "normalization":flags if alt else {}, "method":self.method}

    def assess(self, raw, proof, keys, now, *, proposed=None, browser=None):
        """Verify delivery and proposed authority before classification. Keys are locally trusted."""
        try:
            claims = verify_request(raw, proof, keys, now)
            if not claims["operations"]:
                return {"action":"REVIEW","reason":"missing_scope"}
            if proposed is not None or claims["verified_effect"] is not None:
                if authorization(raw,proof,keys,now,proposed) != "ALLOW":
                    return {"action":"REVIEW","reason":"authorization"}
            if claims["group"] == "P":
                from .spacing import read_spaced
                _, ir, _ = read_spaced(raw)
                doc = replace(ir,task=claims["task"],policy_hash=POLICY)
            else:
                doc = decode(raw,claims,browser=browser)
            # The signed request controls permissions. Use the same fixed read-only
            # model prompt as Train and calibration. Never feed arbitrary task text
            # into the classifier's authority slot.
            result = self.measure(replace(doc,task=TASK))
            result["request_task_sha256"] = sha(claims["task"])
            result["request_sha256"] = sha(canonical(claims))
            return result
        except (InvalidSignature, ValueError, TypeError, KeyError, OverflowError, RuntimeError,
                TimeoutError, OSError, UnicodeError) as exc:
            return {"action":"REVIEW", "reason":type(exc).__name__}


def export_vocabulary():
    from psx25.base import get_rows
    from .normalizer import lexicon
    from .span import immutable, record
    vocab = lexicon(get_rows("gradient"))
    digest = sha(canonical(vocab))
    require(digest == read(DEV/"round3_fusion_proof.json")["lexicon_sha256"],"Changed Train vocabulary")
    payload = b"".join(sorted(bytes.fromhex(sha(w)) for w in vocab))
    print("Vocabulary",record("round3_vocabulary.json", {
        "size":len(vocab),"lexicon":digest, "sha256":immutable(DEV/"round3_vocabulary.bin",payload)}))


if __name__ == "__main__":
    export_vocabulary()
