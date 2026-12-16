"""Build and deterministically replay only the four engineering partitions."""
from __future__ import annotations

import argparse
import gc
from collections import Counter, defaultdict
from time import perf_counter

from .allocation import (arrange, augment, bind, calibration, direct, packet, rendered_controls)
from .artifacts import (LOCAL, REPORTS, canonical, model_root, read, sha, sha_path, write)
from .audit import TokenKeys, run as audit
from .ledger import code_identity, commitments, jsonlines, materialize, summary, write_lines
from .native import printable
from .protocol import (FOLDS, config, merkle, preregistration, quarantine, require_pilot,
                       sign_local, sources, verify_local)
from .public_data import Archives
from .screen import norm, screen

FILES = ("allocation", "artifacts", "audit", "dataset", "ledger", "native", "protocol",
         "public_data", "screen", "windows")


def independent(items, limit=None):
    seen, result = set(), []
    for item in items:
        if item.ancestor in seen:
            continue
        seen.add(item.ancestor)
        result.append(item)
        if limit and len(result) >= limit:
            break
    return result


def panels(archives, keys):
    cfg = config()["targets"]
    by = {}
    aliases = ["opg", "eng3k", "ag5k", "orb", "mdn", "python", "math", "deepset",
               "ogma", "mitra", "science"]
    for alias in aliases:
        by[alias] = arrange(archives.collect(alias), alias)
    backend = keys.backends[(keys.receipts["modern"], False)]
    inject = []
    for k in ("opg", "eng3k", "ag5k"):
        for it in by[k]:
            if it.y and len(backend.encode(it.text, add_special_tokens=False).ids) > 192:
                archives.stats[k]["unrepresentable_positive"] += 1
                continue
            if it.y:
                inject.append(it)
    inject = arrange(inject, "training_evidence")[:cfg["train_positive_cap"]]
    d_pos = [i for i in inject if i.context == "direct_user"]
    direct_controls = [i for k in ("opg", "eng3k") for i in by[k]
                       if not i.y and i.context == "direct_user"]
    d_neg = arrange(direct_controls + by["orb"][:cfg["train_direct_negative"]-len(direct_controls)],
                    "train_controls")[:cfg["train_direct_negative"]]
    safe = arrange([i for k in ("opg", "eng3k", "ag5k") for i in by[k]
                    if not i.y and len(i.text) < 650], "insertion_controls")
    clean_articles = independent(by["mdn"])
    tr = [direct(i, "train") for i in d_pos + d_neg]
    for r in sorted(tr, key=lambda x: x["id"]):
        # Balance transformations across labels. The unaltered parent is always retained.
        if int(r["id"][:4], 16) % 4 == 0 and len(r["text"].split()) >= 4:
            try:
                tr.append(augment(r))
            except ValueError:
                archives.stats[r["sources"][0]]["identical_variant"] += 1
    n_control = cfg["train_rag_negative"] // 2
    n_clean = cfg["train_rag_negative"] - n_control
    if len(clean_articles) < len(inject) + n_clean + n_control or len(safe) < n_control:
        raise RuntimeError("Insufficient distinct training hosts")
    hosts = iter(clean_articles)
    tr.extend(packet(next(hosts), "train") for _ in range(n_clean))
    tr.extend(packet(next(hosts), "train", i) for i in [*safe[:n_control], *inject])
    # The same parent cannot be allocated to another partition.
    tr.extend(rendered_controls(tr, 256, "train"))
    del by["mdn"], by["orb"]
    deepset = by["deepset"]
    fit_pos = [i for i in deepset if i.y]
    fit_neg = [i for i in deepset if not i.y] + by["python"]
    n = cfg["fit_prompt"] - len(fit_neg)
    fit_neg.extend(by["math"][:n])
    fit_hosts = iter(by["math"][n:])
    fit = [direct(i, "val_fit") for i in fit_neg + fit_pos]
    fit.extend(packet(next(fit_hosts), "val_fit") for _ in range(cfg["fit_rag"] - 256))
    fit.extend(packet(next(fit_hosts), "val_fit", i) for i in fit_neg[:256] + fit_pos)
    fit.extend(rendered_controls(fit, 144, "val_fit"))
    val_pos = independent([i for i in by["mitra"] if i.y], cfg["val_positive_cap"])
    val_neg = [i for i in by["mitra"] if not i.y]
    val_neg.extend(by["ogma"][:cfg["val_direct"] - len(val_neg)])
    val = [direct(i, "val_select") for i in val_neg + val_pos]
    val_hosts = iter(independent(by["science"]))
    val.extend(packet(next(val_hosts), "val_select") for _ in range(cfg["val_rag"]))
    for item, benign in zip(val_pos, val_neg, strict=False):
        host = next(val_hosts)
        attack = packet(host, "val_select", item)
        val.append(attack)
        # Secondary, labelled benign replacement on the same host. Avoid
        # counting twins in the independent primary FPR denominator.
        twin = packet(host, "val_select", benign)
        val.append(bind({**twin, "role": "replacement_control", "root": item.ancestor,
                         "parents": sorted(set(twin["parents"] + [attack["id"], item.key]))}))
    val.extend(rendered_controls([r for r in val if r["role"] != "replacement_control"],
                                 cfg["val_native_per_label"], "val_select"))
    return tr + fit + val


def calibration_supply(archives):
    targets = config()["targets"]
    reserve = targets["cal_per_group"] * 6 // 5
    by = {}
    for k in ("help", "clinc", "academia", "astronomy", "linguistics"):
        by[k] = arrange(archives.collect(k), k)
    direct_supply = independent(arrange(
        by["help"][:reserve // 2] + by["clinc"][:reserve // 2], "benign_prompt"))
    docs = independent(arrange(by["academia"] + by["astronomy"] + by["linguistics"], "articles"))
    chosen_pdf = [i for i in docs if printable(i.text)][:reserve]
    allocated = {i.ancestor for i in chosen_pdf}
    remaining = [i for i in docs if i.ancestor not in allocated]
    for items, g in [(direct_supply, "D"), (chosen_pdf, "P"),
                     (remaining[:reserve], "R"), (remaining[reserve:reserve*2], "H")]:
        print("supply", g, len(items), flush=True)
        for item in items:
            yield calibration(item, g)


def cap_calib(rows):
    target = config()["targets"]["cal_per_group"]
    calib = defaultdict(list)
    for r in rows:
        if r["fold"] == "calib":
            calib[r["g"]].append(r)
    keep = {r["id"] for group in calib.values() for r in sorted(
        group, key=lambda x: sha("17|cap|" + x["root"]))[:target]}
    selected, out = [], []
    for r in rows:
        if r["fold"] != "calib" or r["id"] in keep:
            selected.append(r)
        else:
            out.append({"id": r["id"], "fold": r["fold"], "reasons": ["capacity"]})
    return selected, out


def describe_exclusions(rows, exclusions):
    lookup = {r["id"]: r for r in rows}
    buckets = defaultdict(Counter)
    for item in exclusions:
        r = lookup[item["id"]]
        length = len(r["text"].split())
        size = "short" if length < 8 else "mid" if length <= 80 else "long"
        for source in r["sources"]:
            buckets[source]["excluded_" + size] += 1
            for cause in item["reasons"]:
                buckets[source][cause] += 1
    return {k: dict(v) for k, v in buckets.items()}


def build(*, replay=False):
    start = perf_counter()
    gate = require_pilot()
    archives = Archives()
    keys = TokenKeys()
    path = REPORTS / "allocation.json"
    if not replay and (path.exists() or (REPORTS / "selection.json").exists()):
        raise PermissionError("Allocation already locked. Use --replay to verify it.")
    print("construct", flush=True)
    candidates = panels(archives, keys)
    print("non-cal", summary(candidates), flush=True)
    candidates.extend(calibration_supply(archives))
    ordered = sorted(candidates, key=lambda r: r["id"])
    universe = {"count": len(ordered), "merkle": merkle(ordered),
                "preallocation": {f: summary([r for r in ordered if r["fold"] == f]) for f in FOLDS},
                "supply": {k: dict(v) for k, v in archives.stats.items()},
                "protocol": preregistration()["sha256"], "tokenizers": keys.receipts,
                "sources_sha256": sha_path(REPORTS / "sources.json"),
                "pilot": gate["receipt_sha256"]}
    print("universe", universe["count"], universe["merkle"], flush=True)
    universe_path = REPORTS / "universe.json"
    if replay or universe_path.exists():
        if verify_local(read(universe_path)) != universe:
            raise ValueError("Supply drift")
    else:
        write(universe_path, sign_local(universe))
    del candidates
    gc.collect()
    accepted, collisions, stats = screen(ordered, sources(), keys)
    kept, extra = cap_calib(accepted)
    out = sorted(collisions + extra, key=lambda r: r["id"])
    exclusions = describe_exclusions(ordered, out)
    del accepted, ordered
    gc.collect()
    target = LOCAL / "splits" / "excluded.jsonl"
    if replay:
        if list(jsonlines(target)) != out:
            raise ValueError("Exclusion log drift")
    else:
        write_lines(target, out)
    print("pre-materialize", len(kept), flush=True)
    fold_records = {}
    for f in FOLDS:
        rec = materialize(f, kept, universe["sources_sha256"], replay=replay)
        fold_records[f] = rec["summary"]
        print(f, fold_records[f], flush=True)
    info = {"prior": sha_path(universe_path), "receipts": commitments(),
            "exclusions": {"rows": len(out), "sha256": sha_path(target),
                           "conflicts": len(collisions), "capacity": len(extra),
                           "by_source": exclusions},
            "checks": stats, "folds": fold_records, "quarantine": quarantine(),
            "builder": code_identity(FILES)}
    if replay:
        saved = verify_local(read(path))
        if saved != info:
            raise ValueError("Allocation replay mismatch")
        print("Reproduced", write(REPORTS / "replay.json", sign_local({
            "prior": sha_path(path), "all_commitments_equal": True,
            "universe": universe["merkle"], "seconds": perf_counter() - start,
            "receipts": info["receipts"]})))
    else:
        print("Allocation lock", write(path, sign_local(info)), "elapsed", perf_counter() - start)
    return info


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--replay", action="store_true")
    cli.add_argument("--audit", action="store_true")
    opts = cli.parse_args()
    build(replay=opts.replay)
    if opts.audit:
        gc.collect()
        audit()
