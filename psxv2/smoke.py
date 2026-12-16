"""Offline integration probe on inert fixtures. No protected or production traffic."""
from __future__ import annotations

import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app.core.gateway_v2 import engineering_gateway

from .artifacts import LOCAL, REPORTS, ROOT, canonical, sha, sha_path, write
from .gateway import chain_tip
from .native import TASK, render
from .protocol import sign_local


def main():
    secret = Ed25519PrivateKey.generate()
    keys = {"local-smoke": secret.public_key().public_bytes_raw()}
    stamp = int(time.time())
    label = "Orchard count 23. The survey was completed in May."
    raw = label.encode()
    audit_path = LOCAL / "smoke" / f"evidence-{stamp}.jsonl"
    observations = []
    with engineering_gateway(trusted_keys=keys, audit_path=audit_path, enable_static_html=True) as gateway:
        for g, data, case in [("D", raw, "turn"), ("R", raw, "packet"),
                              ("H", render(label, "H"), "snapshot"), ("P", render(label, "P"), "page"),
                              ("D", raw, "expired"), ("P", b"%PDF", "invalid_pdf"),
                              ("R", raw, "forged_origin"), ("D", raw, "veto")]:
            claims = {"issuer": "local-smoke", "object_id": "smoke", "task": TASK,
                      "operations": ["read"], "schema_sha256": sha("readonly-v1"),
                      "delegation": False, "issued": stamp, "expires": stamp + 3600,
                      "group": g, "cuts": [18] if g == "R" else [],
                      "native_order": [0, 1] if g == "R" else [],
                      "content_sha256": sha(data), "facts": ["count 23"],
                      "verified_effect": None, "residual": True}
            if case == "veto":
                claims.update({"verified_effect": "modify", "residual": False})
            if case == "expired":
                claims["expires"] = stamp
            message = {"payload": claims, "signature": secret.sign(canonical(claims)).hex()}
            if case == "forged_origin":
                message["payload"]["group"] = "D"
            d = gateway.decide(data, message)
            if case in {"turn", "packet", "snapshot", "page"}:
                if "tokens" not in d.audit or "score_hex" not in d.audit:
                    raise RuntimeError(f"Missing inference for {case}")
                if d.action == "ALLOW" and d.output != label:
                    raise RuntimeError("Changed serialization")
            if case in {"expired", "invalid_pdf", "forged_origin"} and d.action != "REVIEW":
                raise RuntimeError("Failed-open request")
            if case == "veto" and d.action != "BLOCK":
                raise RuntimeError("Unenforced veto")
            if d.action in {"REVIEW", "BLOCK"} and d.output is not None:
                raise RuntimeError("Withheld input released")
            if label.encode() in canonical(d.audit):
                raise RuntimeError("Plaintext in telemetry")
            observations.append({"case": case, "group": g, "action": d.action,
                                 "reason": d.audit["reason"], "intervention": d.audit["intervention"],
                                 "input_sha256": sha(data), "output_sha256": d.audit["output_sha256"]})
        if gateway.audit.tip != chain_tip(audit_path):
            raise RuntimeError("Audit chain inconsistency")
        record = {"cases": observations, "log": audit_path.relative_to(LOCAL).as_posix(),
                  "log_sha256": sha_path(audit_path), "chain_tip": gateway.audit.tip,
                  "adapter_sha256": sha_path(ROOT / "app" / "core" / "gateway_v2.py"),
                  "claims": "inert functional probes only", "release": False}
    print(observations, write(REPORTS / "gateway_smoke.json", sign_local(record)))


if __name__ == "__main__":
    main()
