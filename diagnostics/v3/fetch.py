"""Fetch the first twelve March 2025 math.CO entries, unmodified. No substitutions."""

import hashlib
import time
import urllib.request
from pathlib import Path

IDS = "00181 00189 00222 00277 00406 00472 00558 00644 00662 00759 00766 00798".split()
CACHE = Path("../audit3/public")
if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    for tail in IDS:
        key = "2503." + tail
        dest = CACHE / (key + ".pdf")
        if dest.exists():
            continue
        url = "https://arxiv.org/pdf/" + key
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                raw = r.read(25000000)
                assert raw.startswith(b"%PDF") and len(raw) < 25000000
            dest.write_bytes(raw)
            print(key, len(raw), hashlib.sha256(raw).hexdigest(), flush=True)
        except Exception as e:
            print(key, str(e), flush=True)
            if not any(CACHE.glob("*.pdf")) and not isinstance(
                e, urllib.error.HTTPError
            ):
                raise
        time.sleep(3.5)
