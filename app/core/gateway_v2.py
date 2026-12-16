"""Explicit local Phase 2 entry point. No legacy checkpoint, model server or network client."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path


@contextmanager
def engineering_gateway(*, trusted_keys: dict[str, bytes], audit_path: Path,
                        tier: float = .005, enable_static_html: bool = False):
    """Use only for offline diagnostics. The independent release gate stays closed.

    Callers pin their own issuer public keys, control the read-only operations
    schema, and keep the audit directory private. A decision carries no right
    to make a model call or invoke a tool.
    """
    from contextlib import nullcontext

    from psxv2.artifacts import REPORTS, read, sha_path
    from psxv2.freeze import method_id, selection
    from psxv2.gateway import AuditLog, Gateway
    from psxv2.inference import configure, engine_for
    from psxv2.protocol import GROUPS, verify_local
    from psxv2.render_cache import executable_lock, paths
    from psxv2.results import load_thresholds
    from psxv2.static_html import StaticBrowser

    if not trusted_keys or any(not k or len(v) != 32 for k, v in trusted_keys.items()):
        raise ValueError("Missing pinned issuer key")
    configure()
    lock = selection()
    evidence = verify_local(read(REPORTS / "validation.json"))
    if (evidence["release"] or evidence["thresholds_sha256"] != sha_path(REPORTS / "calibration.json")
            or evidence["alias"] != lock["alias"] or tier not in lock["tiers"]):
        raise RuntimeError("No matching engineering receipt")
    thresholds = load_thresholds(lock)["normalized"]
    bound = {g: thresholds[g][tier] for g in GROUPS}
    engine = engine_for(lock["alias"])
    audit = AuditLog(audit_path)
    token_hash = verify_local(read(REPORTS / "audit.json"))["tokenizers"][lock["alias"]]
    with (StaticBrowser() if enable_static_html else nullcontext()) as browser:
        if browser and executable_lock(browser) != verify_local(read(paths("calib")[2]))["parser"]:
            raise RuntimeError("Static adapter changed")
        service = Gateway(engine, dict(trusted_keys), bound, method_id("normalized", lock),
                          lock["manifests"]["calib"], token_hash, browser=browser, audit=audit)
        yield service
