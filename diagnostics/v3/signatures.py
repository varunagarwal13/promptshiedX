import collections
import json
from pathlib import Path

from ledger import save

from psx25.base import signed
from psxv2.artifacts import sha_path

a = {}
for top in ("reports/v2", "reports/v25", "results/v3", "results/v4", "results/v45"):
    for fn in Path(top).rglob("*.json"):
        d = json.loads(fn.read_bytes())
        if isinstance(d, dict) and "public_key" in d and "payload" in d:
            signed(fn)
            a[fn.as_posix()] = sha_path(fn)
print(collections.Counter(s.rsplit("/", 1)[0] for s in a))
save("signed.json", a)
