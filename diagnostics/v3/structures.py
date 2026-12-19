import collections
import hashlib

import numpy as np
import pymupdf as fitz
from ledger import pairs, rows, save

fails = {
    m["id"]: m
    for m, p in pairs("P")
    if p["views"]["native"].get("failure") == "empty_scan"
}
data = []
with open("v3_artifacts/stage/P.native", "rb") as fp:
    for row in rows("v3_artifacts/stage/P.jsonl.gz"):
        for item in row["members"]:
            i = item["gold"]["id"]
            if i not in fails:
                continue
            m = fails[i]
            start, n, h = item["raw"]
            fp.seek(start)
            raw = fp.read(n)
            assert hashlib.sha256(raw).hexdigest() == m["native_sha256"] == h
            with fitz.open(stream=raw, filetype="pdf") as d:
                p = d[1]
                (im,) = p.get_image_info()
                pix = p.get_pixmap(dpi=150, colorspace=fitz.csGRAY)
                arr = np.frombuffer(pix.samples, np.uint8).reshape(
                    pix.height, pix.width
                )
                y, x = np.where(arr < 200)
                data.append(
                    dict(
                        id=i,
                        sha=h,
                        y=m["y"],
                        layer=m["layer"],
                        pages=len(d),
                        repaired=d.is_repaired,
                        password=d.needs_pass,
                        trace=len(p.get_texttrace()),
                        image=[im["width"], im["height"]],
                        box=[int(q) for q in [x.min(), y.min(), x.max(), y.max()]],
                        ink=len(x),
                        chars=m["chars"],
                    )
                )
                if len(data) < 4 and not m["y"]:
                    print([len(u) for u in item["views"]], m["chars"])
assert len(data) == len(fails)
for k in data[0]:
    if k not in ["sha", "id", "box"]:
        print(k, collections.Counter(str(d[k]) for d in data).most_common(5))
save("structures.json", data)
