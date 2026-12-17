"""Static self-contained table explorer. Everything is reconstructed from the signed outputs."""
import csv
import json
from pathlib import Path

from .panels import WIDE, TITLES, LABELS
from .transport import output


def render(folder, doc):
    index = {}
    for file in sorted((folder/"tables").glob("*.csv")):
        with file.open("r", encoding="utf-8", newline="") as s:
            rows = list(csv.reader(s))
        index[file.stem] = rows
    archive = {"panels": list(WIDE), "titles": TITLES, "methods": LABELS, "ledger": doc["evidence"]["ledger"],
               "counts": {p: [doc["panels"][p][k] for k in ("n_attack", "n_benign", "clusters")]
                          for p in WIDE}, "tables": index}
    data = json.dumps(archive, ensure_ascii=True, separators=(",", ":"), allow_nan=False).replace("<",r"\u003c")
    template = Path(__file__).with_name("explorer.html").read_text("utf8")
    page = template.replace("/*LEDGERS*/", data)
    if page.count('id="observations"') != 1 or "/*LEDGERS*/" in page:
        raise ValueError("Missing portal data")
    with output(folder/"TABLES.html") as out:
        out.write(page.encode())
