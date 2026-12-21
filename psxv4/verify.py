"""Fail closed on changed, missing or unlisted v4 artifacts. Replay is opt-in."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "results" / "v4_dev" / "SHA256SUMS"
ALLOWED = {
    "psxv4",
    "results/v4_dev",
    "reports/v4",
}


def files():
    for parent in sorted(ALLOWED):
        for path in sorted((ROOT / parent).iterdir()):
            if path.is_symlink():
                raise ValueError(f"Symlink in artifact root {parent}")
            if path.is_dir() and path.name in {"__pycache__", "work"}:
                continue
            if not path.is_file():
                raise ValueError(f"Unexpected directory {path.name}")
            if path != CATALOG:
                yield path.relative_to(ROOT).as_posix(), path


def digest(path):
    h = sha256()
    with path.open("rb") as handle:
        for data in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def catalog():
    return "".join(f"{digest(path)}  {rel}\n" for rel, path in sorted(files())).encode("utf8")


def validate():
    if CATALOG.is_symlink() or not CATALOG.is_file():
        raise ValueError("Missing or linked checksum catalog")
    inventory = dict(files())
    seen = set()
    for row in CATALOG.read_text(encoding="utf8").splitlines():
        expected, rel = row.split("  ", 1)
        if not re.fullmatch("[0-9a-f]{64}", expected) or rel not in inventory:
            raise ValueError(f"Unrecognized artifact: {rel}")
        path = inventory[rel]
        parent = path.resolve(strict=True).parent.relative_to(ROOT).as_posix()
        if path.is_symlink() or parent not in ALLOWED or rel in seen:
            raise ValueError(f"Invalid catalog path: {rel}")
        actual = digest(path)
        if actual != expected:
            raise ValueError(f"Checksum mismatch: {rel}")
        seen.add(rel)
    if not seen or seen != inventory.keys():
        raise ValueError(f"Missing catalog entries: {sorted(inventory.keys() - seen)}")
    print(f"Verified {len(seen)} development artifact hashes.")


def replay(full):
    expected = ROOT.parent / ".psx2-env" / "Scripts" / "python.exe"
    if sys.version_info[:2] != (3, 11) or Path(sys.executable).resolve() != expected.resolve():
        raise RuntimeError("Run with the designated .psx2-env Python 3.11 interpreter")
    if Path.cwd().resolve() != ROOT or any(os.environ.get(k) != v for k,v in
            (("PYTHONPATH","."),("OMP_NUM_THREADS","1"),("OPENBLAS_NUM_THREADS","1"))):
        raise RuntimeError("Set the documented development environment and run from the repository root")
    if full:
        # Sequential processes keep GPU memory bounded. These commands have no
        # arbitrary split, device, report path or model arguments.
        for stage in (
                ("psx25.audit","splits","--check"),
                ("psxv4.coverage","--receipts-only"),("psxv4.coverage",),
                ("psxv4.coverage","--admit-fresh"),("psxv4.admission_replay",),
                ("psxv4.coverage","--admit-manuals"),("psxv4.coverage","--admit-spacing"),
                ("psxv4.coverage","--replay-projections"),
                ("psxv4.fit_span","--replay"),("psxv4.detector",),
                ("psxv4.score_replay",),("psxv4.service_replay",),("psxv4.scan_decisions",)):
            print("Replaying",*stage,flush=True)
            subprocess.run([sys.executable,"-B","-u","-m",*stage],cwd=ROOT,check=True)
    from . import attribution, field_dev, gate, operating, regrade, report, stacking
    for action in (stacking.train,operating.calibrate,regrade.regrade,field_dev.run,
                   attribution.run,gate.run,report.check):
        print("Checking",action.__module__,action.__name__,flush=True)
        action()
    validate()


def main():
    cli = argparse.ArgumentParser()
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--publish", action="store_true", help="Explicitly regenerate the v4 dev catalog")
    modes.add_argument("--replay", action="store_true", help="Recompute decision evidence from bound logits")
    modes.add_argument("--full", action="store_true", help="Also rerun admission, training and GPU checks")
    args = cli.parse_args()
    if args.publish:
        if CATALOG.is_symlink():
            raise ValueError("Unexpected catalog target")
        CATALOG.write_bytes(catalog())
    validate()
    if args.replay or args.full:
        replay(args.full)


if __name__ == "__main__":
    main()
