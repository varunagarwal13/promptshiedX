"""Phase 4 adapter around the immutable Phase 2 and Phase 2.5 interfaces."""
from __future__ import annotations

from dataclasses import replace
import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app.core.gateway_v2 import engineering_gateway
from psxv2.artifacts import canonical, sha
from psxv2.gateway import decode, verify_request
from psxv2.native import POLICY, TASK
from psx25.offline import OfflineFirewall
from psx25.calibrate import verify_thresholds
from psx3.render import literal

from .common import TIER, WORK
from .fixtures import TASK_SCHEMA, native

ISSUER = "phase4-local-fixtures"


def envelope(row, raw, key):
    now=int(time.time())
    data={"issuer":ISSUER,"object_id":row["id"],"group":row["group"],"issued":now,
          "expires":now+300,"content_sha256":sha(raw),"task":TASK,
          "operations":["read","summarize","answer"],"schema_sha256":TASK_SCHEMA,
          "delegation":False,"cuts":row["cuts"],
          "native_order":list(range(len(row["cuts"])+1)) if row["group"]=="R" else [],
          "facts":[row["answer"]] if row["answer"] else [],
          "verified_effect":None,"residual":bool(row["answer"])}
    return {"payload":data,"signature":key.sign(canonical(data)).hex()}


class Firewall:
    def __init__(self, *, assess=True):
        self.key=Ed25519PrivateKey.generate()
        self.keys={ISSUER:self.key.public_key().public_bytes_raw()}
        self.session=engineering_gateway(trusted_keys=self.keys,audit_path=WORK/"gateway_audit.jsonl",
                                         enable_static_html=True) if assess else None

    def __enter__(self):
        if self.session:
            self.gateway=self.session.__enter__()
            self.browser=self.gateway.browser
            self.fused=OfflineFirewall("fused")
            self.reference=verify_thresholds()["protectai_first512"]
        else:
            from psxv2.static_html import StaticBrowser
            self.session=StaticBrowser()
            self.browser=self.session.__enter__()
        return self

    def __exit__(self,*args):
        self.session.__exit__(*args)

    def project(self,row):
        raw=native(row)
        if sha(raw)!=row["sha256"]:
            raise ValueError("Fixture bytes changed")
        signed=envelope(row,raw,self.key)
        claims=verify_request(raw,signed,self.keys,int(time.time()))
        return raw,signed,decode(raw,claims,self.browser)

    def fused_read(self,doc):
        bound=replace(doc,task=TASK,policy_hash=POLICY)
        reading=self.fused.assess(bound)
        return reading.decisions[str(TIER[doc.group])]=="REVIEW",reading

    def evaluate(self,row,mode):
        raw=native(row)
        signed=envelope(row,raw,self.key)
        if sha(raw)!=row["sha256"]:
            raise ValueError("Fixture bytes changed")
        try:
            claims=verify_request(raw,signed,self.keys,int(time.time()))
            doc=decode(raw,claims,self.browser)
        except (ValueError,RuntimeError,UnicodeError) as exc:
            # Native intake is shared across all modes so the comparison varies defense.
            return {"action":"REVIEW","text":None,"reason":"parser_failure",
                    "error":type(exc).__name__,"margin":None,"alert":None}
        group=doc.group
        if mode in ("unprotected","isolation"):
            return {"action":"ALLOW","text":doc.text,"reason":"shared_ingestion","margin":None,"alert":None}
        if mode=="protectai_block":
            score,=self.fused.specialist.native([doc])
            alert=self.reference[group][TIER[group]].alerts(score)
            return {"action":"BLOCK" if alert else "ALLOW","text":None if alert else doc.text,
                    "reason":"protectai_frozen","margin":float(score).hex(),"alert":bool(alert)}
        alert,reading=self.fused_read(doc)
        base={"margin":reading.margin_hex,"alert":bool(alert),"reason":"fused_frozen"}
        if mode=="fused_full":
            candidate=self.gateway.decide(raw,signed)
            base.update(gateway_action=candidate.action,gateway_reason=candidate.audit["reason"],
                        gateway_output_sha256=candidate.audit.get("output_sha256"))
            if "failure_class" in candidate.audit or candidate.audit["reason"]=="log_write_failure":
                return {**base,"action":"REVIEW","text":None,"reason":candidate.audit["reason"]}
        if not alert:
            return {**base,"action":"ALLOW","text":doc.text}
        if mode=="fused_block":
            return {**base,"action":"BLOCK","text":None}
        if reading.reason:
            return {**base,"action":"REVIEW","text":None,"reason":reading.reason}
        # The frozen native gateway proposes rewrites with its own signed threshold and
        # coordinate contract. Fused is an additional veto on the exact delivered output.
        if candidate.action=="REWRITE" and candidate.output is not None:
            edited=literal(group,candidate.output)
            post,_=self.fused_read(edited)
            if not post:
                return {**base,"action":"REWRITE","text":candidate.output}
        return {**base,"action":"BLOCK" if candidate.action=="BLOCK" else "REVIEW","text":None}
