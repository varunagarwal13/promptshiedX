"""Check the Track B release catalog without training or reading data ledgers."""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "results" / "v4_dev" / "SHA256SUMS"
ALLOWED = {
    "psxv4",
    "results/v4_dev",
    "reports/v4",
}


def main():
    seen = set()
    for row in CATALOG.read_text(encoding="utf8").splitlines():
        expected, rel = row.split("  ", 1)
        path = ROOT / rel
        parent = path.resolve(strict=True).parent.relative_to(ROOT).as_posix()
        if path.is_symlink() or parent not in ALLOWED or rel in seen:
            raise ValueError(f"Invalid catalog path: {rel}")
        actual = sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Checksum mismatch: {rel}")
        seen.add(rel)
    if not seen:
        raise ValueError("Empty catalog")
    print(f"Verified {len(seen)} development artifact hashes.")


if __name__ == "__main__":
    main()
