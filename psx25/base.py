"""Hash-pinned Phase 2 dependencies and strictly separated study roles."""
from __future__ import annotations

from pathlib import Path

from psxv2.artifacts import ROOT, REPORTS, canonical, read, sha, sha_path, write
from psxv2.ledger import commitments, load_fold
from psxv2.protocol import sign_local, verify_local

STORE = ROOT / "v25_artifacts"
OUT = ROOT / "reports" / "v25"
CFG = ROOT / "configs" / "v25"
KEY = "041ed15a31046d331c3f40399c0e30276433527d76f6d2d3ace47f2ccdf7b4df"
PRIOR = "ad7f27d5b8e5fcdda24839df8ece4774414f5c211b55d4a9f7bd15c7e68eb9c0"
ROLES = {"gradient": "train", "fusion": "val_fit", "threshold": "calib", "report": "val_select"}
PURPOSE = {"gradient": "fit", "fusion": "stack", "threshold": "calibrate", "report": "validation"}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def signed(path):
    obj = read(path)
    check(obj["public_key"] == KEY and obj["independent"] is False, "Unexpected signer")
    return verify_local(obj)


def save(path, record):
    if path.exists():
        raise FileExistsError(f"Immutable report exists: {path.name}")
    obj = sign_local(record)
    check(obj["public_key"] == KEY, "Wrong signing key")
    return write(path, obj)


def receipts(paths):
    return {p.relative_to(ROOT).as_posix(): sha_path(p) for p in paths}


def modules(*names):
    return receipts(Path(__file__).parent / (name + ".py") for name in names)


def subset_identity():
    return receipts((CFG / "study.json", OUT / "REGISTRATION.md", OUT / "TAIL_AUDIT.md",
                     OUT / "tail.json", OUT / "PHASE2_ARCHITECTURE_CHANGELOG.md"))


def config():
    cfg = read(CFG / "study.json")
    check(cfg["phase"] == "2.5" and cfg["roles"] == ROLES and cfg["allow_test"] is False
          and cfg["release"] is False and cfg["old_catalog"] == PRIOR
          and sha_path(REPORTS / "SHA256SUMS") == PRIOR
          and signed(REPORTS / "checksum_receipt.json")["catalog_sha256"] == PRIOR,
          "Study or reference archive changed")
    check(commitments() == cfg["manifests"], "Development commitments changed")
    check(signed(REPORTS / "integrity.json")["fold_sha256"] == cfg["manifests"],
          "Prior checks missing")
    return cfg


def get_rows(role):
    if role not in ROLES:
        raise PermissionError("Unknown role")
    config()
    if role in ("threshold", "report"):
        lock = signed(OUT / "freeze.json")
        check(lock["frozen"] and lock["manifests"] == commitments(), "Unfrozen scoring")
    if role == "report":
        check(signed(OUT / "thresholds.json")["freeze"] == sha_path(OUT / "freeze.json"),
              "Unbound operating policy")
    rows = load_fold(ROLES[role], purpose=PURPOSE[role])
    check(rows and all(r["fold"] == ROLES[role] for r in rows), "Wrong partition")
    return rows


def lock_prerequisites():
    from psxv2.training import require_allocation

    cfg = config()
    prior = require_allocation()
    check(prior["receipts"] == cfg["manifests"], "Manifest drift")
    old = (REPORTS / "SHA256SUMS").read_text(encoding="utf8")
    index = {name: digest for digest, name in (s.split("  ", 1) for s in old.splitlines())}
    for name in ("reports/v2/audit.json", "reports/v2/replay.json", "reports/v2/integrity.json",
                 "reports/v2/selection.json", "reports/v2/validation.json",
                 "reports/v2/calibration.json", "reports/v2/environment.lock.txt"):
        check(sha_path(ROOT / name) == index[name], "Prior evidence drift")
    check(sha_path(OUT / "PHASE2_ARCHITECTURE_CHANGELOG.md") == cfg["old_documents"]
          == index["ARCHITECTURE_CHANGELOG.md"], "Missing archived report")
    for source in (ROOT / "psxv2").glob("*.py"):
        check(sha_path(source) == index[source.relative_to(ROOT).as_posix()], "Prior code drift")
    check(signed(OUT / "tail.json")["source"] == index["reports/v2/validation.json"],
          "Tail audit drift")
    return {"prior": PRIOR, "manifests": cfg["manifests"], "study": subset_identity(),
            "schema": sha(canonical(ROLES)), "release": False}
