"""Collect a bounded public technical-document sample. Preserve every byte."""
import gzip
import re
import time
import urllib.error
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

from psxv2.artifacts import read, sha, sha_path, write
from .fetch import OUT, STORE, get, require

BASE = STORE / "field"
RECEIPT = OUT / "field.json"
DOCS = {
    "gdb": ("https://sourceware.org/gdb/current/onlinedocs/gdb.html/", 76),
    "binutils": ("https://sourceware.org/binutils/docs/binutils/", 32),
    "putty": ("https://www.chiark.greenend.org.uk/~sgtatham/putty/0.83/htmldoc/", 10),
}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pages = set()

    def handle_starttag(self, tag, attrs):
        href = (dict(attrs).get("href") or "").split("#", 1)[0]
        if tag == "a" and re.fullmatch(r"[\w\-_.]+\.html", href) and href != "index.html":
            self.pages.add(href)


def order(names, count):
    return sorted(set(names), key=lambda name: sha("psx3-field|" + name))[:count]


def collect(family):
    receipts, pages = {}, []
    if family in DOCS:
        origin, n = DOCS[family]
        idx = BASE / (family + "_index.html")
        first = "Chapter1.html" if family == "putty" else "index.html"
        receipts[idx.name] = get(origin + first, idx, cap=5_000_000)
        parser = Links()
        parser.feed(idx.read_text("utf-8", errors="replace"))
        parser.close()
        names = parser.pages
        if family == "putty":
            names = {f"Chapter{i}.html" for i in range(1, 11)}
        require(names, "No source links " + family)
        pages = [(name, origin + name) for name in order(names, n)]
    elif family == "cran":
        idx = BASE / "PACKAGES.gz"
        receipts[idx.name] = get("https://cran.r-project.org/src/contrib/PACKAGES.gz", idx,
                                 cap=6_000_000)
        with gzip.open(idx, "rt", encoding="utf8") as stream:
            names = re.findall(r"^Package: ([a-zA-Z][a-zA-Z0-9.]+)$", stream.read(), re.M)
        require(len(names) >= 1000, "Missing package catalog")
        pages = [(x+".pdf", f"https://cran.r-project.org/web/packages/{x}/{x}.pdf")
                 for x in order(names, 92)]
    elif family == "rfc":
        pages = [(x+".pdf", f"https://www.rfc-editor.org/rfc/{x}.pdf")
                 for x in order((f"rfc{num}" for num in range(8650, 9700)), 46)]
    else:
        raise ValueError(family)
    logs = {}
    for name, url in pages:
        key = family + "/" + sha(name)[:20] + Path(name).suffix
        if not (BASE / key).exists():
            time.sleep(1.05)
        try:
            info = get(url, BASE / key, cap=10*1024*1024)
            logs[key] = {**info, "family": family}
        except (OSError, ValueError) as exc:
            logs[key] = {"url": url, "family": family,
                         "failure": str(getattr(exc, "code", type(exc).__name__))}
        if len(logs) % 20 == 1:
            print(family, len(logs), Counter("failure" in r for r in logs.values()), flush=True)
    return receipts, logs


def fetch():
    if RECEIPT.exists():
        # For immutable replay, only fetch the URLs on the original receipt.
        data = read(RECEIPT)
        for key, value in {**data["indices"], **data["attempts"]}.items():
            if "sha256" in value:
                if not (BASE/key).exists():
                    time.sleep(1.05)
                get(value["url"], BASE/key, size=value["bytes"], digest=value["sha256"])
        return
    data = {"indices": {}, "attempts": {}}
    # One request at a time per origin.
    with ThreadPoolExecutor(max_workers=4) as pool:
        pending = [pool.submit(collect, f) for f in ("cran", "rfc", "putty", "gdb")]
        pending[-1].result()
        pending.append(pool.submit(collect, "binutils"))
        for f in pending:
            ids, docs = f.result()
            data["indices"].update(ids)
            data["attempts"].update(docs)
    write(RECEIPT, data)
    print("field.json", sha_path(RECEIPT))


if __name__ == "__main__":
    fetch()
