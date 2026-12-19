import pymupdf as fitz
from crop import read_pdf
from fetch import CACHE, IDS
from ledger import pairs, rows, save

from psx3.development import verify
from psx3.disjoint import join
from psxv2.artifacts import sha_path

dev = verify()
total = 0
for panel in ("D", "R", "P", "H", "FP", "FH", "A"):
    ids = {m["id"]: m["native_sha256"] for m, p in pairs(panel)}
    total += len(ids)
    for unit in rows(f"v3_artifacts/stage/{panel}.jsonl.gz"):
        for obj in unit["members"]:
            m = obj["gold"]
            if m["id"] not in ids:
                continue
            expected = ids.pop(m["id"])
            assert expected == m["native_sha256"]
            dev["texts"].extend(v for v in obj["views"] if v.strip())
            dev["groups"].extend(obj["ancestors"] + [m["id"], unit["unit"]])
            dev["native"].append(m["native_sha256"])
    assert not ids
assert total == 30315
files = {}
items = []
for tail in IDS:
    i = "2503." + tail
    path = CACHE / (i + ".pdf")
    row = files[i] = dict(url="https://arxiv.org/pdf/" + i)
    if not path.exists():
        row["status"] = "unavailable"
        continue
    row.update(sha256=sha_path(path), size=path.stat().st_size)
    with fitz.open(path) as doc:
        row["pages"] = len(doc)
        text = "\n".join(p.get_text() for p in doc)
    items.append((i, [text], [i, row["sha256"]], [row["sha256"]]))
assert len({item[3][0] for item in items}) == len(items)
print([(i, r.get("pages")) for i, r in files.items()], flush=True)
ok, bad, audit = join(items, {"arxiv": "arxiv.org/math.CO"}, dev=dev)
save(
    "admission.json",
    dict(
        files=files,
        phase3=total,
        dev=84154,
        join=audit,
        excluded={i: sorted(v) for i, v in bad.items()},
    ),
)
for i in sorted(ok):
    row = files[i]
    path = CACHE / (i + ".pdf")
    assert row["sha256"] == sha_path(path)
    try:
        old, new, log = read_pdf(path.read_bytes())
        row.update(base=list(old.failures), retry=list(new.failures), attempt=log)
        new.validate()
        row.update(
            status="parsed",
            same=old.text == new.text,
            ocr=sum(p["ocr_ran"] for p in old.views["pages"]),
        )
    except Exception as e:
        row.update(
            status="outside_quota" if row["pages"] > 20 else "refused",
            exception=type(e).__name__,
            reason=str(e)[:90],
        )
    print(i, row["status"], flush=True)
save("public.json", {i: files[i] for i in sorted(ok)})
