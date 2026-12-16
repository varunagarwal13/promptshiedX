"""Allowed development partitions and fail-closed receipts.

There is deliberately no test-data loader. An independent steward may later
attest to intersections using a signed aggregate statement, never raw rows.
"""
from __future__ import annotations

from enum import Enum
from pathlib import Path

from .artifacts import CONFIGS, LOCAL, REPORTS, canonical, read, sha, sha_path, write


class Fold(str, Enum):
    TRAIN = "train"
    MINE = "val_fit"
    VAL = "val_select"
    CAL = "calib"


class Group(str, Enum):
    DIRECT = "D"
    RAG = "R"
    PDF = "P"
    HTML = "H"


GROUPS = tuple(x.value for x in Group)
FOLDS = tuple(x.value for x in Fold)
FORBIDDEN = ("test", "heldout", "held_out", "eval", "validation", "dev-",
             "agentdojo", "injecagent", "gentel", "final_")
INTERSECTIONS = ("source", "document", "ancestor", "exact", "normalized", "eight",
                 "minhash", "near", "token", "short", "payload", "task")
PREFIX = "psx-v2-engineering-1"


def config() -> dict:
    cfg = read(CONFIGS / "engineering.json")
    if (cfg["phase"] != 2 or cfg["release_permitted"] is not False or
            tuple(cfg["allowed_folds"]) != FOLDS or tuple(cfg["groups"]) != GROUPS):
        raise PermissionError("Wrong phase or unapproved fold")
    return cfg


def sources() -> dict:
    pins = read(CONFIGS / "sources.json")
    families, datasets = {}, {}
    for key, spec in pins.items():
        fold = Fold(spec["split"]).value
        for attr, seen in (("family", families), ("dataset", datasets)):
            ident = spec[attr].casefold()
            if seen.setdefault(ident, fold) != fold:
                raise ValueError("Upstream split conflict")
        full = (spec["dataset"] + "/" + spec["path"]).lower()
        if any(t in full for t in FORBIDDEN) or ".." in full or "\\" in full:
            raise PermissionError("Held-out or unsafe source")
        if not key.isalnum():
            raise ValueError("Invalid source ID")
    return pins


def split_path(fold: Fold | str) -> Path:
    fold = Fold(fold)
    return LOCAL / "splits" / (fold.value + ".jsonl")


def merkle(leaves) -> str:
    nodes = [bytes.fromhex(sha(b"\x00" + canonical(leaf))) for leaf in leaves]
    if not nodes:
        raise ValueError("An empty partition is not evidence")
    while len(nodes) > 1:
        nodes = [bytes.fromhex(sha(b"\x01" + nodes[j] + nodes[j + 1]))
                 if j + 1 < len(nodes) else nodes[j]
                 for j in range(0, len(nodes), 2)]
    return nodes[0].hex()


def preregistration() -> dict:
    locks = sorted(CONFIGS.glob("*"))
    files = {p.name: sha_path(p) for p in locks if p.is_file()}
    files["REGISTRATION.md"] = sha_path(REPORTS / "REGISTRATION.md")
    files["AMENDMENT.md"] = sha_path(REPORTS / "AMENDMENT.md")
    return {"protocol": PREFIX, "files": files, "sha256": sha(canonical(files))}


def quarantine() -> dict:
    request = read(CONFIGS / "quarantine.json")
    if request["holdout_read"] is not False or request["inference_allowed"] is not False:
        raise PermissionError("Phase 2 cannot open the final population")
    return {**request, "config_sha256": sha_path(CONFIGS / "quarantine.json"),
            "real_intersections_verified": False, "n_read": 0, "n_scored": 0,
            "status": "CLOSED_NO_STEWARD_PROOF", "release": False}


def check_attestation(proof: dict, trusted_public_key: bytes, expected: dict) -> None:
    """Verify a steward's digest-only proof. This cannot enable a holdout read."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    obj, signature = proof["payload"], bytes.fromhex(proof["signature"])
    Ed25519PublicKey.from_public_bytes(trusted_public_key).verify(signature, canonical(obj))
    if (obj["scope"] != "development-vs-sealed" or obj["development"] != expected or
            set(expected) != set(FOLDS) or not all(expected.values()) or
            obj["sealed_count"] <= 0 or len(bytes.fromhex(obj["sealed_root"])) != 32):
        raise ValueError("Unbound proof")
    if obj["intersections"] != {k: 0 for k in INTERSECTIONS}:
        raise ValueError("Incomplete or positive intersection report")


def hardware_passed(alias: str) -> dict:
    reports = sorted((REPORTS / "pilots").glob(f"{alias}_*.json"))
    cfg = read(CONFIGS / "pilot.json")
    for report in reports:
        rec = read(report)
        if (rec.get("gate_passed") is True and not rec["probe"] and rec["alias"] == alias
                and rec["pilot_config_sha256"] == sha_path(CONFIGS / "pilot.json")
                and rec["model_receipt_sha256"] == sha_path(REPORTS / "models" / (alias + ".json"))
                and rec["device"]["available"] and rec["restore"]["matches"]
                and rec["timed_train_seconds"] >= cfg["seconds"]
                and rec["timed_updates"] >= cfg["measured"] and rec["skipped_updates"] == 0
                and rec["peak_process_GiB"] <= cfg["peak_ram_GiB"]
                and rec["peak_gpu_reserved_MiB"] <= cfg["peak_gpu_MiB"]
                and min(rec["block_rates"]) >= cfg["minimum_seq_s"]):
            return {**rec, "receipt_sha256": sha_path(report)}
    raise RuntimeError(f"No passing full GPU pilot for {alias}")


def require_pilot() -> dict:
    for alias in read(CONFIGS / "pilot.json")["backbone_priority"]:
        try:
            return hardware_passed(alias)
        except RuntimeError:
            pass
    raise RuntimeError("Complete hardware gate first")


def sign_local(record: dict) -> dict:
    """Local tamper-evidence only. This key is never an independent steward's key."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    keyfile = LOCAL / "private" / "engineering.ed25519"
    keyfile.parent.mkdir(parents=True, exist_ok=True)
    if not keyfile.exists():
        with keyfile.open("xb") as out:
            out.write(Ed25519PrivateKey.generate().private_bytes_raw())
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    return {"payload": record, "public_key": key.public_key().public_bytes_raw().hex(),
            "signature": key.sign(canonical(record)).hex(), "independent": False}


def verify_local(receipt: dict) -> dict:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    obj = receipt["payload"]
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(receipt["public_key"])).verify(
        bytes.fromhex(receipt["signature"]), canonical(obj))
    return obj
