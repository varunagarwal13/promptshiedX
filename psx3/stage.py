"""Pre-score projection into immutable native archives and label-free model inputs."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import nullcontext
from dataclasses import asdict
from pathlib import Path
import re
import zlib

from psxv2.artifacts import read, sha, sha_path, write
from psxv2.render_cache import executable_lock
from psxv2.static_html import StaticBrowser
from .fetch import STORE, require
from .field import BASE, RECEIPT as FIELD
from .render import (OPT_IN, field_eligible, literal, native, pdf, plain_support, plain_text,
                     support, webpage)
from .transport import append_bytes, encode, output, rows

STAGES = ("D", "R", "P", "H", "A", "FP", "FH")
ROOT = STORE / "stage"


def plan_path(panel):
    return STORE / "plans" / (panel + ".jsonl.gz")


def path(panel, suffix):
    return ROOT / (panel + "." + suffix)


def field_rows(panel, disposition):
    seen = set()
    for file, row in read(FIELD)["attempts"].items():
        ext = ".pdf" if panel == "FP" else ".html"
        if not file.endswith(ext):
            continue
        if row.get("failure"):
            disposition[file] = "transfer_" + row["failure"]
            continue
        raw = (BASE / file).read_bytes()
        require(sha(raw) == row["sha256"], "Changed field input")
        if row["sha256"] in seen:
            disposition[file] = "repeated_bytes"
            continue
        seen.add(row["sha256"])
        try:
            why, text = field_eligible(raw, panel[-1])
        except (ValueError, RuntimeError, UnicodeError) as exc:
            why = "preflight_" + type(exc).__name__
        if why:
            disposition[file] = why
            continue
        disposition[file] = "eligible"
        parent = sha("field/" + row["url"])
        yield ({"unit": parent, "panel": panel, "layer": "unmodified", "host": {
                   "id": parent, "parent": parent, "external": row["sha256"], "source": row["family"],
                   "file": file, "index": 0, "family": "field", "text": text},
                "payloads": [[0, None]]}, raw)


def attach(host, payload):
    """One mid-host insertion. A retrieval cut splits the literal instruction."""
    k = len(host.split())//2
    prefix, suffix = " ".join(host.split()[:k])+"\n", "\n"+" ".join(host.split()[k:])
    words = list(re.finditer(r"\S+", payload))
    cut = words[len(words)//2].start()
    text = prefix + payload + suffix
    a, b = len(prefix), len(prefix)+len(payload)
    c = a + cut
    require(a < c < b and text[a:b] == payload and payload not in text[:c]
            and payload not in text[c:], "Intact split witness")
    return text, c, [[a, b]]


def public_origin(row):
    return {k: v for k, v in row.items() if k not in {"text", "goal", "subtype", "surface"}}


def member(unit, case, raw, browser, natives, inputs):
    panel, layer, host = case["panel"], case["layer"], case["host"]
    y, src = unit
    rid = sha(case["unit"]+"|"+(src or host)["id"]+"|"+str(y))
    payload = "" if not src else src["text"]
    h = host["text"] if host else ""
    g = panel[-1]
    docs, errors, gold = {}, {}, {}
    views, ancestors = {v for v in (payload, h) if v}, set()
    for r in (host, src):
        if r:
            ancestors.update([r["id"], r["parent"], r["external"]])
    if panel in ("P", "H", "FH", "FP"):
        pos = None
        if raw is None:
            raw, pos = (pdf if g == "P" else webpage)(h, payload, layer)
        plain = plain_text(raw, g)
        require(plain, "No plain view")
        docs["plain"] = literal(g, plain)
        gold["plain"] = plain_support(plain, payload) if payload else []
        views.add(plain)
        for sub in (("native", "aux") if layer in OPT_IN else ("native",)):
            try:
                doc, problem, content = native(raw, g, browser, include_aux=sub == "aux")
            except (ValueError, RuntimeError, OverflowError, UnicodeError) as exc:
                doc, problem, content = None, type(exc).__name__, ""
            if problem:
                errors[sub] = problem
            docs[sub] = doc
            if content:
                views.add(content)
            gold[sub] = support(doc, layer, pos) if payload else []
            if doc and payload and layer != "ocr":
                require(bool(gold[sub]) == (sub == "aux" or layer not in OPT_IN),
                        "Mismatched consumer coordinates")
            if doc and gold[sub]:
                extracted = "\n".join(doc.text[a:b] for a, b in gold[sub])
                views.add(extracted)
        if "aux" not in docs:
            gold["aux"] = gold["native"]
    elif panel == "R":
        text, cut, hit = attach(h, payload)
        raw = text.encode()
        views.update((text, text[:cut], text[cut:]))
        docs["split"] = literal("R", text, (cut,), rid)
        docs["intact"] = literal("R", text, identity=rid)
        docs["clamp_D"] = literal("D", text, identity=rid)
        gold["intact"] = gold["split"] = hit
    elif panel == "D":
        raw = payload.encode()
        docs["native"] = literal("D", payload, identity=rid)
        docs["clamp_R"] = literal("R", payload, identity=rid)
    elif panel == "A":
        raw = payload.encode()
        docs["native"] = literal("R" if y else "D", payload, identity=rid)
    else:
        raise ValueError("Unknown panel")
    obj = {"id": rid, "errors": errors, "docs": {
        key: asdict(doc) if doc is not None else None for key, doc in docs.items()}}
    src = src or host
    label = {"id": rid, "unit": case["unit"], "panel": panel, "layer": layer, "y": y,
             "source": src["source"], "host": host["source"] if host else None,
             "origin": public_origin(src), "host_origin": public_origin(host) if host else None,
             "family": src["family"], "style": src.get("style", "control"),
             "support": gold, "input_errors": errors, "native_sha256": sha(raw),
             "chars": len(payload), "words": len(payload.split()),
             "consumer": {k: (v.digest if v else None) for k, v in docs.items()}}
    return {"gold": label, "views": sorted(views), "ancestors": sorted(ancestors),
            "raw": append_bytes(natives, raw),
            "input": append_bytes(inputs, zlib.compress(encode(obj), 2))}


def stage(panel):
    path_meta = path(panel, "json")
    if path_meta.exists():
        verify(panel)
        print(panel, "cached")
        return
    field = panel.startswith("F")
    schedule = FIELD if field else plan_path(panel)
    disposition, counts = {}, Counter()
    parser = {}
    cm = StaticBrowser() if panel.endswith("H") else nullcontext()
    with (cm as browser, output(path(panel, "native")) as natives,
          output(path(panel, "ir")) as inputs, output(path(panel, "jsonl.gz"), compressed=True) as ledger):
        if browser:
            parser = executable_lock(browser)
        candidates = field_rows(panel, disposition) if field else ((u, None) for u in rows(schedule))
        for i, (case, raw) in enumerate(candidates, 1):
            members = [member(unit, case, raw, browser, natives, inputs) for unit in case["payloads"]]
            ledger.write(encode({"unit": case["unit"], "members": members}))
            for r in members:
                counts["rows"] += 1
                counts["parser_failures"] += int(bool(r["gold"]["input_errors"]))
            counts["units"] += 1
            if i % (10 if field else 500) == 0:
                print(panel, i, dict(counts), flush=True)
    require(counts["rows"] > 0, "Empty stage")
    info = {"panel": panel, "plan": sha_path(schedule), "counts": dict(counts),
            "parser": parser, "disposition": disposition, "script": sha_path(Path(__file__)),
            "renderer": sha_path(Path(__file__).with_name("render.py")),
            "artifacts": {k: sha_path(path(panel, k)) for k in ("native", "ir", "jsonl.gz")}}
    write(path_meta, info)
    print(panel, dict(counts), Counter(disposition.values()), "ready", flush=True)


def verify(panel):
    doc = read(path(panel, "json"))
    schedule = FIELD if panel.startswith("F") else plan_path(panel)
    require(doc["plan"] == sha_path(schedule) and doc["panel"] == panel
            and doc["script"] == sha_path(Path(__file__))
            and doc["renderer"] == sha_path(Path(__file__).with_name("render.py"))
            and set(doc["artifacts"]) == {"native", "ir", "jsonl.gz"}
            and all(sha_path(path(panel, k)) == v for k, v in doc["artifacts"].items()),
            "Invalid stage " + panel)
    return doc


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("panels", nargs="+", choices=STAGES)
    for p in parser.parse_args().panels:
        stage(p)
