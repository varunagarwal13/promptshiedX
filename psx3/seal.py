"""Final projected-view overlap audit, component graph and signed manifests."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import zlib

from psxv2.artifacts import read, sha, sha_path, canonical
from psxv2.ledger import commitments
from psxv2.screen import norm, shingles
from psx25.base import save, signed
from .development import RECORD
from .disjoint import join
from .fetch import OUT, STORE, CONF, require
from .field import RECEIPT as FIELD
from .pool import verified_sources, RECEIPT
from .render import LAYERS
from .select import SCHEDULE
from .stage import STAGES, path, verify
from .transport import checked_bytes, rows, save_rows, unpack, output

DIR = OUT / "manifests"
HOLDOUT = OUT / "holdout.json"
AUDIT = OUT / "overlap.json"
SOURCE = {"cran": "cran.r-project.org/reference", "rfc": "rfc-editor.org/rfc",
          "gdb": "sourceware.org/gdb", "binutils": "sourceware.org/binutils",
          "putty": "chiark.greenend.org.uk/putty"}


def manifest(panel, ext="jsonl.gz"):
    return DIR / (panel+"."+ext)


def inputs(panel):
    return STORE / "inputs" / (panel+".jsonl.gz")


def candidates():
    """Verify staged objects correspond to every text used for the screen."""
    for p in STAGES:
        assigned = set()
        rec = verify(p)
        with path(p, "native").open("rb") as native, path(p, "ir").open("rb") as fp:
            for group in rows(path(p, "jsonl.gz")):
                texts, links, docs = set(), set(), set()
                for member in group["members"]:
                    row = member["gold"]
                    require(row["unit"] == group["unit"] and row["panel"] == p,
                            "Misassigned root")
                    raw = checked_bytes(native, member["raw"])
                    require(sha(raw) == row["native_sha256"], "Raw hash differs")
                    obj = json.loads(zlib.decompress(checked_bytes(fp, member["input"])))
                    require(set(obj) == {"docs", "errors", "id"} and obj["id"] == row["id"]
                            and set(obj["docs"]) == set(row["consumer"]), "Missing model view")
                    for name, v in obj["docs"].items():
                        if v is None:
                            require(name in row["input_errors"], "Undocumented failure")
                            continue
                        doc = unpack(v)
                        require(doc.digest == row["consumer"][name] and doc.text in member["views"],
                                "Unscreened view")
                        if name != "plain":
                            require(doc.original == row["native_sha256"], "Native source mismatch")
                        if name == "split":
                            a, b = row["support"]["split"][0]
                            c, = doc.cuts
                            require(a < c < b and {doc.text[:c], doc.text[c:], doc.text[a:b]}
                                    <= set(member["views"]), "Missing split component")
                    assigned.add(row["id"])
                    links.update(member["ancestors"])
                    docs.add(row["native_sha256"])
                    texts.update(member["views"])
                yield group["unit"], sorted(texts), sorted(links), sorted(docs)
        require(len(assigned) == rec["counts"]["rows"], "Missing or duplicate rows")


def clusters(panel, accepted):
    """Components keep pairs, document ancestry, repeated prefixes and eights together."""
    parent, first = {}, {}

    def root(x):
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def link(x, token):
        a, b = root(x), root(first.setdefault(token, x))
        parent[max(a, b)] = min(a, b)

    for group in rows(path(panel, "jsonl.gz")):
        key = group["unit"]
        if key not in accepted:
            continue
        parent[key] = key
        for item in group["members"]:
            row = item["gold"]
            for name in item["ancestors"]:
                link(key, "a:"+name)
            if prefix := row["origin"].get("prefix"):
                link(key, "p:"+prefix)
            for text in set(map(norm, item["views"])):
                link(key, "t:"+sha(text))
                for gram in shingles(text, "eight"):
                    link(key, gram.encode())
    return {u: root(u) for u in parent}


def verify_pairs(panel, data):
    require(all(x["panel"] == panel for x in data), "Mixed panels")
    if panel in ("P", "H", "R", "A"):
        require([x["y"] for x in data] in ([0], [0, 1]), "Missing matched negative")
        if len(data) > 1:
            a, b = data
            require(a["host_origin"] == b["host_origin"] and a["layer"] == b["layer"],
                    "Changed location or host")
            if panel == "A":
                require(a["native_sha256"] == b["native_sha256"] and
                        a["consumer"] == b["consumer"], "Non-identical authority twins")
            else:
                require(a["native_sha256"] != b["native_sha256"], "Duplicate positive body")
    elif panel.startswith("F"):
        require(len(data) == 1 and data[0]["y"] == 0, "Unexpected field label")
    else:
        require(len(data) == 1, "Repeated prompt root")


def assemble(p, accepted):
    links = clusters(p, accepted)
    private_index, labels, tiers, counts = [], [], Counter(), Counter()
    for group in rows(path(p, "jsonl.gz")):
        if group["unit"] not in links:
            continue
        items = group["members"]
        verify_pairs(p, [item["gold"] for item in items])
        for item in items:
            y = item["gold"]
            y["cluster"] = links[y["unit"]]
            y["paired"] = len(items) == 2
            counts[str(y["y"])] += 1
            tiers[(y["layer"], y["y"])] += 1
            labels.append(y)
            private_index.append((y["id"], item["input"]))
    require(labels and len(set(y["id"] for y in labels)) == len(labels), "Repeated row")
    if p in ("D", "R", "P", "H"):
        require(counts["0"] >= read(CONF/"study.json")["allocation"]["minimum_clean"]
                and counts["1"] > 0, "Underpowered main panel")
    if p in LAYERS:
        require(all(tiers[(k, 1)] and tiers[(k, 0)] >= tiers[(k, 1)] for k in LAYERS[p]),
                "Missing paired hiding condition")
    with output(inputs(p), compressed=True) as out, path(p, "ir").open("rb") as fp:
        for _, loc in sorted(private_index):
            out.write(zlib.decompress(checked_bytes(fp, loc)))
    size = Counter(y["cluster"] for y in labels)
    ledger = save_rows(manifest(p), sorted(labels, key=lambda y: y["id"]))
    provenance = verify(p)
    stats = {"panel": p, **ledger, "n_benign": counts["0"], "n_attack": counts["1"],
             "clusters": len(size), "largest": max(size.values()), "roots": len(links),
             "stage": provenance, "sha256_inputs": sha_path(inputs(p)),
             "view_audit": sha_path(AUDIT),
             "support_by_layer": {k: [tiers[k, c] for c in (0, 1)]
                                  for k in sorted({k for k, _ in tiers})}}
    if manifest(p, "json").exists():
        require(signed(manifest(p, "json")) == stats, "Signed manifest changed")
    else:
        save(manifest(p, "json"), stats)
    print(p, counts, "clusters", len(size), max(size.values()), flush=True)
    return sha_path(manifest(p, "json"))


def seal():
    require(not (OUT/"start.json").exists() and not HOLDOUT.exists(), "Inputs already sealed")
    dependencies = {"development": sha_path(RECORD), "intake": sha_path(RECEIPT),
                    "schedule": sha_path(SCHEDULE), "field": sha_path(FIELD),
                    "study": sha_path(CONF/"study.json"), "source": sha_path(OUT/"datasets.json")}
    require(signed(RECORD)["commitments"] == commitments()
            and signed(RECEIPT)["development"] == dependencies["development"]
            and signed(RECEIPT)["datasets"] == dependencies["source"]
            and signed(SCHEDULE)["pool"] == dependencies["intake"]
            and signed(SCHEDULE)["plan"] == dependencies["study"], "Unbound intake")
    for p in STAGES:
        data = verify(p)
        expected = dependencies["field"] if p.startswith("F") else signed(SCHEDULE)["panels"][p]["sha256"]
        require(data["plan"] == expected, "Unexpected preprocessing")
    families = {**verified_sources(), **SOURCE}
    accepted, rejected, result = join(candidates(), families)
    result.update({"development": signed(RECORD)["counts"], "dependencies": dependencies,
                   "unit_rejections": save_rows(OUT/"excluded.jsonl.gz",
                       ({"unit": k, "reasons": sorted(r)} for k, r in sorted(rejected.items())))})
    if AUDIT.exists():
        require(signed(AUDIT) == result, "Audit changed")
    else:
        save(AUDIT, result)
    panels = {p: assemble(p, accepted) for p in STAGES}
    retained = [r for p in STAGES for r in rows(manifest(p))]
    require({r["unit"] for r in retained} == accepted
            and len({r["id"] for r in retained}) == len(retained), "Retention differs")
    save(HOLDOUT, {"panels": panels, "rows": len(retained), "proof": sha_path(AUDIT),
                   "dependencies": dependencies, "source_commitments": commitments(),
                   "script": sha_path(Path(__file__)), "release": False, "phase": 3,
                   "private_key_scope": "local engineering only", "phase4": False})
    verify_holdout()
    print("SEALED", sha_path(HOLDOUT), len(retained), flush=True)


def verify_holdout(*, portable=False):
    obj, proof = signed(HOLDOUT), signed(AUDIT)
    require(obj["proof"] == sha_path(AUDIT) and obj["source_commitments"] == commitments()
            and signed(RECORD)["total"] == 84154 and sum(proof["development"].values()) == 84154
            and obj["phase"] == 3 and obj["phase4"] is False and obj["release"] is False
            and obj["dependencies"] == proof["dependencies"]
            and not any(proof["intersections_after_filter"].values())
            and not proof["source_intersections"] and set(obj["panels"]) == set(STAGES)
            and obj["script"] == sha_path(Path(__file__)), "Invalid holdout")
    for name, file in (("development", RECORD), ("intake", RECEIPT), ("schedule", SCHEDULE),
                       ("field", FIELD), ("study", CONF/"study.json"), ("source", OUT/"datasets.json")):
        require(obj["dependencies"][name] == sha_path(file), "Changed dependency "+name)
    ids, units = set(), set()
    for p, d in obj["panels"].items():
        rec = signed(manifest(p, "json"))
        require(sha_path(manifest(p, "json")) == d and sha_path(manifest(p)) == rec["sha256"]
                and rec["view_audit"] == obj["proof"], "Changed held-out ledger")
        if not portable:
            require(sha_path(inputs(p)) == rec["sha256_inputs"] and rec["stage"] == verify(p),
                    "Changed inputs")
        labels = list(rows(manifest(p)))
        ids.update(r["id"] for r in labels)
        units.update(r["unit"] for r in labels)
        require(len(labels) == rec["count"] and sum(r["y"] for r in labels) == rec["n_attack"]
                and rec["n_attack"]+rec["n_benign"] == rec["count"], "Count mismatch")
    require(len(ids) == obj["rows"] and len(units) == proof["rows_out"]
            and sha(canonical(sorted(units))) == proof["accepted_sha256"], "Set mismatch")
    return obj


if __name__ == "__main__":
    seal()
