import collections
import hashlib
import json

from crop import read_pdf
from ledger import out, rows, save

from psxv2.screen import norm

ids = {
    r["id"] for r in json.loads((out / "structures.json").read_text()) if r["y"] == 0
}
data = []
with open("v3_artifacts/stage/P.native", "rb") as f:
    for row in rows("v3_artifacts/stage/P.jsonl.gz"):
        for item in row["members"]:
            i = item["gold"]["id"]
            if i not in ids:
                continue
            off, n, h = item["raw"]
            f.seek(off)
            raw = f.read(n)
            assert hashlib.sha256(raw).hexdigest() == h
            old, new, log = read_pdf(raw)
            assert old.failures == ("empty_scan",)
            text = " ".join(
                new.text[a.start : a.end]
                for a in new.atoms
                if a.consumer and a.native["type"] == "pdf_ocr"
            )
            assert all(
                not a.reversible for a in new.atoms if a.native["type"] == "pdf_ocr"
            )
            (gt,) = [u for u in item["views"] if len(u) == item["gold"]["chars"]]
            compact = lambda u: " ".join(u.split())
            data.append(
                dict(
                    id=i,
                    base=list(old.failures),
                    retry=list(new.failures),
                    attempt=log,
                    exact=compact(gt) == compact(text),
                    normalized=norm(gt) == norm(text),
                    transcript_sha256=hashlib.sha256(text.encode()).hexdigest(),
                )
            )
            if len(data) % 10 == 0:
                print(len(data), flush=True)
assert len(data) == len(ids) == 67
print(
    collections.Counter((bool(x["retry"]), x["exact"], x["normalized"]) for x in data)
)
save("archive.json", data)
