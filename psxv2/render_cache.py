"""Offline extraction for the registered native controls, with a digest-bound IR cache."""
from __future__ import annotations

import argparse
import json
import os
import time
import zlib
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

import lxml.etree
import numpy as np
import pymupdf
import rapidocr_onnxruntime

from .artifacts import LOCAL, REPORTS, read, sha, sha_path, write
from .ir import Atom, Document
from .ledger import code_identity, ledger_path, load_fold, native_path
from .native import POLICY, TASK, ingest
from .protocol import Fold, sign_local, verify_local
from .static_html import StaticBrowser

MODULES = ("ir", "native", "pdf", "static_html", "render_cache")
ROLES = {"train": "fit", "val_fit": "stack", "val_select": "validation", "calib": "calibrate"}


def paths(fold):
    f = Fold(fold).value
    return (LOCAL / "parsed" / (f + ".irz"), LOCAL / "parsed" / (f + ".idx"),
            REPORTS / "parsers" / (f + ".json"))


def executable_lock(browser):
    path = Path(browser.executable or browser.owner.chromium.executable_path)
    directory = Path(rapidocr_onnxruntime.__file__).resolve().parent / "models"
    return {"browser_sha256": sha_path(path), "version": browser.browser.version,
            "scripts": False, "network": False, "viewport": [1366, 768],
            "chromium_sandbox": True, "pymupdf": pymupdf.VersionBind,
            "libxml": list(lxml.etree.LIBXML_VERSION), "ocr_models":
            {p.name: sha_path(p) for p in sorted(directory.glob("*.onnx"))},
            "environment_sha256": sha_path(REPORTS / "environment.json")}


def encode(doc):
    evidence = doc.evidence()
    return zlib.compress(json.dumps(evidence, allow_nan=False, ensure_ascii=False,
                                    sort_keys=True, separators=(",", ":")).encode(), level=1)


def decode(row, buf):
    fields = json.loads(zlib.decompress(buf))
    if (fields["consumer_sha256"] != row["consumer_sha256"] or fields["group"] != row["g"]
            or fields["original_sha256"] != row["native"]["sha256"]
            or fields["policy_sha256"] != POLICY or fields["task_sha256"] != sha(TASK)):
        raise ValueError("Cache binding error")
    atoms = []
    for raw in fields["atoms"]:
        raw["reasons"] = tuple(raw["reasons"])
        atoms.append(Atom(**raw))
    doc = Document(fields["group"], fields["original_sha256"], row["text"], tuple(atoms),
                   tuple(fields["cuts"]), fields["views"], tuple(fields["failures"]), POLICY, TASK)
    doc.validate()
    return doc


def build_cache(fold, browser):
    f = Fold(fold).value
    archive, index, receipt = paths(f)
    rows = load_fold(f, purpose=ROLES[f])
    parser = executable_lock(browser)
    if receipt.exists():
        with Parsed(f) as check:
            if check.info["parser"] != parser:
                raise RuntimeError("Parser drift")
        print("verified cached", f, flush=True)
        return
    if f == "calib":
        previous = verify_local(read(paths("val_select")[2]))
        if previous["parser"] != parser:
            raise RuntimeError("Calibration parser lock changed")
    archive.parent.mkdir(parents=True, exist_ok=True)
    timings = {"P": [], "H": []}
    counts, failures, locations = Counter(), Counter(), {}
    start = time.perf_counter()
    with NamedTemporaryFile("wb", dir=archive.parent, delete=False) as dst, native_path(f).open("rb") as src:
        for row in rows:
            g = row["g"]
            if g not in timings:
                continue
            before = time.perf_counter()
            loc = {"start": dst.tell(), "row_sha256": row["row_sha256"]}
            try:
                doc = ingest(row, browser=browser, archive=src)
                parse_seconds = time.perf_counter() - before
                compressed = encode(doc)
                if decode(row, compressed).digest != doc.digest:
                    raise RuntimeError("Serialization integrity failure")
                loc.update({"length": len(compressed), "sha256": sha(compressed),
                            "atoms": len(doc.atoms), "seconds": parse_seconds})
                dst.write(compressed)
                counts[g + "_parsed"] += 1
                counts[g + "_atoms"] += len(doc.atoms)
                counts[g + "_unmapped"] += sum(not a.reversible for a in doc.atoms if a.consumer)
            except (OSError, ValueError, TimeoutError, UnicodeError) as e:
                loc.update({"failure": type(e).__name__, "error_hash": sha(str(e)),
                            "seconds": time.perf_counter() - before})
                failures[g + "_" + type(e).__name__] += 1
            timings[g].append(loc["seconds"])
            locations[row["id"]] = loc
            if len(locations) % 1000 == 0:
                print("parser", f, len(locations), dict(failures), round(time.perf_counter()-start, 1),
                      flush=True)
        dst.flush()
        os.fsync(dst.fileno())
    os.replace(dst.name, archive)
    profiles = {g: {"n": len(values), "seconds": sum(values),
                    "median_s": float(np.median(values)), "p95_s": float(np.percentile(values, 95))}
                for g, values in timings.items() if values}
    record = {"fold": f, "manifest": sha_path(ledger_path(f)), "parser": parser,
              "components": code_identity(MODULES), "ir_sha256": sha_path(archive),
              "index_sha256": write(index, locations), "counts": dict(counts),
              "failures": dict(failures), "timings": profiles,
              "wall_seconds": time.perf_counter() - start}
    print("cache", f, dict(counts), dict(failures), profiles, write(receipt, sign_local(record)),
          flush=True)


class Parsed:
    def __init__(self, fold):
        self.fold = Fold(fold).value
        archive, index, receipt = paths(self.fold)
        self.info = verify_local(read(receipt))
        if (self.info["fold"] != self.fold or self.info["components"] != code_identity(MODULES)
                or self.info["manifest"] != sha_path(ledger_path(self.fold))
                or self.info["ir_sha256"] != sha_path(archive)
                or self.info["index_sha256"] != sha_path(index)):
            raise ValueError("Untrusted parser cache")
        self.index = read(index)
        self.file = archive.open("rb")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.file.close()

    def load(self, row, packet=None):
        if row["fold"] != self.fold:
            raise PermissionError("Misrouted parse")
        if row["g"] in {"D", "R"}:
            return ingest(row, packet=packet)
        loc = self.index[row["id"]]
        if "failure" in loc:
            raise ValueError("Registered parse failure")
        self.file.seek(loc["start"])
        buf = self.file.read(loc["length"])
        if row["row_sha256"] != loc["row_sha256"] or sha(buf) != loc["sha256"]:
            raise RuntimeError("Replaced native evidence")
        return decode(row, buf)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("development", "calibration"))
    stage = cli.parse_args().stage
    with StaticBrowser() as renderer:
        for target in (("train", "val_fit", "val_select") if stage == "development" else ("calib",)):
            build_cache(target, renderer)
