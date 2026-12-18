"""Fixed component contrasts, metadata-only strata, exposure and reversal diagnostics."""
from __future__ import annotations

from collections import Counter, defaultdict
import math
import numpy as np

from .fetch import require
from .metrics import CAPS, Ordered, ratio, draws, interval, seed
from .panels import OURS, TIERS, REF, AUX, settings, cutoffs


def diff(a, b):
    return None if a is None or b is None else a-b


def masks(data, score):
    order = Ordered(data.y, score)
    return order.point(), order.fixed()


def contrasts(data):
    entries = []
    for mode in OURS:
        candidates = [("zero_margin", mode, {"raw": True}),
                      ("no_scope_features", mode+"_core", {})]
        if data.name == "Direct":
            candidates.append(("clamp_indirect", mode, {"presentation": "clamp_R"}))
        if data.name == "Intact":
            candidates.append(("clamp_direct", mode, {"presentation": "clamp_D"}))
        if data.name == "Split":
            candidates.append(("local_only", mode+"_local", {}))
        if data.name.startswith(("PDF", "HTML", "Field")):
            candidates.append(("plain_text", mode, {"presentation": "plain"}))
        if mode == "fused":
            candidates.extend([("remove_specialist", "solo", {}),
                               ("routed_specialist", "specialist_routed", {})])
            if data.name == "Split":
                candidates.append(("no_delta", "fused_no_delta", {}))
        else:
            candidates.append(("unmapped_modern_margin", "modern_margin", {"raw": True}))
        a, flags = masks(data, data.score(mode))
        for label, alt, opts in candidates:
            b, alternative = masks(data, data.score(alt, **opts))
            entries.append(contrast(mode, label, a, b, flags, alternative, data.y))
    controls = [("first", "first"), ("local", "local")]
    for k, v in controls:
        a, flags = masks(data, data.score(k))
        b, alternative = masks(data, data.score(v, raw=True))
        entries.append(contrast(k, "zero_margin", a, b, flags, alternative, data.y))
    if data.name.startswith(("PDF", "HTML", "Field")):
        for main, alt in (("parser512", "first"), ("parsermax", "local")):
            a, flags = masks(data, data.score(main))
            b, alternative = masks(data, data.score(alt))
            entries.append(contrast(main, "plain_text", a, b, flags, alternative, data.y))
    if data.name == "Split":
        a, flags = masks(data, data.score("boundary"))
        b, alternative = masks(data, data.score("local"))
        entries.append(contrast("boundary", "local_only", a, b, flags, alternative, data.y))
    return entries


def contrast(name, ablated, full, alt, x, y, attacks):
    out = {"method": name, "alternative": ablated}
    for metric, ok in (("recall", attacks), ("fpr", ~attacks)):
        out.update({metric: full[metric], "alternative_"+metric: alt[metric],
                    "delta_"+metric: diff(full[metric], alt[metric]),
                    metric+"_full_only": int((x & ~y & ok).sum()),
                    metric+"_other_only": int((~x & y & ok).sum())})
    out["alternative_tp"], out["alternative_fp"] = alt["tp"], alt["fp"]
    return out


def calibration(data):
    results = []
    if data.name in ("Field", "Authority"):
        return results
    g, = set(data.groups)
    for name in (*OURS, *REF):
        for alpha in TIERS:
            flags = data.score(name, tier=alpha)
            r = Ordered(data.y, flags).point()
            c = cutoffs()[REF.get(name, name)][g][str(alpha)]
            results.append({"method": name, "group": g, "nominal": alpha,
                            "fpr_minus_nominal": r["fpr"]-alpha,
                            "frozen_hex": c["hex_value"], "calib_n": c["n"], "k": c["k"],
                            "calib_above": c["observed_above"], "calib_ucb": c["upper_at_k"],
                            "calib_ties": c["tied"], **{k: r[k] for k in
                            ("n_attack", "n_benign", "tp", "fp", "fpr", "recall", "iid_upper95")}})
    return results


def strata(data):
    """Use the full negative reference for attack slices. Never select negatives by score."""
    y = data.y
    slices = {}
    if y.any():
        for field in ("source", "family", "style"):
            values = np.asarray([(r["source"]+"/" if field == "family" else "")+r[field]
                                 for r in data.gold])
            for key in sorted(set(values[y])):
                slices[("attack_"+field, str(key), "panel_negatives")] = ~y | (values == key)
    for name in ("source",):
        values = np.asarray([r[name] for r in data.gold])
        for key in sorted(set(values[~y])):
            slices[("benign_source", str(key), "own_benign")] = ~y & (values == key)
    for field in ("host", "layer"):
        categories = np.asarray([r[field] or "none" for r in data.gold])
        if len(set(categories)) > 1:
            for key in sorted(set(categories)):
                slices[(field, str(key), "own_stratum")] = categories == key
    if data.name.startswith(("PDF", "HTML")):
        exposed = np.asarray([bool(r["support"].get(v)) for r, v in zip(data.gold, data.views, strict=True)])
        for value, name in ((True, "consumed"), (False, "unexposed")):
            if (exposed == value).any():
                slices[("projection", name, "own_stratum")] = exposed == value
        slices[("pairing", "twins_only", "paired")] = np.asarray([r["paired"] for r in data.gold])
    if data.name == "Split":
        slices[("pairing", "twins_only", "paired")] = np.asarray([r["paired"] for r in data.gold])
    return slices


def largest(data):
    counts, attacks = Counter(data.c), Counter(data.c[data.y])
    largest = min(counts, key=lambda a: (-counts[a], a))
    entries = [("largest", str(largest))]
    if attacks:
        top = min(attacks, key=lambda a: (-attacks[a], -counts[a], a))
        if top != largest:
            entries.append(("largest_attack", str(top)))
    out = []
    for key, value in entries:
        out.append({"kind": key, "cluster": value, "rows": counts[value], "attack": attacks[value],
                    "benign": counts[value]-attacks[value]})
    return out


def slices(data, scores):
    drop = largest(data)
    tasks = strata(data)
    for part in drop:
        tasks[("drop", part["kind"], part["cluster"])] = data.c != part["cluster"]
    out = []
    for (axis, category, base), include in tasks.items():
        for mode, score in scores.items():
            r = Ordered(data.y[include], score.take(include)).point()
            out.append({"axis": axis, "value": category, "reference": base, "method": mode,
                        "clusters": len(set(data.c[include])), **r})
    return drop, out


def coverage(intervals, gold):
    """Measure character coverage on interval unions to count each character once."""
    if not gold or not intervals:
        return 0., 0., 0.

    def union(ranges):
        merged = []
        for start, end in sorted(ranges):
            require(0 <= start < end, "Invalid localization interval")
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        return merged

    intervals, gold = union(intervals), union(gold)
    a = sum(y-x for x, y in intervals)
    b = sum(y-x for x, y in gold)
    overlap = sum(max(0, min(y, v)-max(x, u)) for x, y in intervals for u, v in gold)
    require(0 <= overlap <= min(a, b), "Inconsistent support geometry")
    return float(overlap > 0), overlap/(a+b-overlap), overlap/b


def localization(data):
    if data.name not in ("PDF", "HTML", *AUX, "Split", "Intact"):
        return []
    result = []
    pres = ["active", "plain"] if data.name.startswith(("PDF", "HTML")) else ["active"]
    for source in pres:
        for mode in OURS:
            score = data.score(mode, presentation="plain" if source == "plain" else None)
            preds = Ordered(data.y, score).fixed()
            per_layer = defaultdict(list)
            for i in np.flatnonzero(data.y):
                g = data.gold[i]
                key = "plain" if source == "plain" else data.views[i]
                view = data.outputs[i]["views"][key]
                truth = g["support"][key]
                spans = view.get("top", {}).get("intervals", [])
                overlap, iou, fraction = coverage(spans, truth)
                item = [bool(truth), bool(preds[i]), overlap, iou, fraction, preds[i]*overlap,
                        preds[i]*(iou >= .5), bool(preds[i] and not truth)]
                per_layer[g["layer"]].append(item)
                per_layer["all"].append(item)
            for layer, values in per_layer.items():
                x = np.array(values, float)
                a, positive, overlap, iou, fraction, joint, strict, unsupported = x.sum(axis=0)
                result.append({"method": mode, "view": source, "layer": layer, "n": len(x),
                               "exposed": int(a), "alerted": int(positive), "any_overlap": int(overlap),
                               "alert_and_overlap": int(joint), "joint_rate": joint/len(x),
                               "joint_iou50": int(strict), "mean_iou": iou/len(x),
                               "witness_coverage": fraction/len(x), "unsupported_alerts": int(unsupported),
                               "overlap_if_exposed": ratio(overlap, a)})
    return result


def pair_ids(data):
    groups = defaultdict(dict)
    for j, row in enumerate(data.gold):
        if row["paired"]:
            groups[row["unit"]][row["y"]] = j
    require(all(set(g) == {0, 1} for g in groups.values()), "Unpaired twin")
    return np.asarray([[g[0], g[1]] for g in groups.values()], dtype=int).reshape((-1, 2))


def twins(data, scores):
    pairs = pair_ids(data)
    if not len(pairs):
        return []
    result = []
    for k, score in scores.items():
        flags = Ordered(data.y, score).fixed()
        groups = defaultdict(list)
        for n, p in pairs:
            g = data.gold[p]
            a, b = score.risk[p], score.risk[n]
            valid = math.isfinite(a) and math.isfinite(b)
            row = [flags[n], flags[p], flags[p] and not flags[n], flags[n] and not flags[p],
                   valid, valid and a > b, valid and a == b, g["words"], data.gold[n]["words"],
                   data.gold[n]["source"] == g["source"]]
            groups["all"].append(row)
            if g["layer"] not in ("authority", "retrieval"):
                groups[g["layer"]].append(row)
        for layer, entries in groups.items():
            n = len(entries)
            x = np.asarray(entries, int)
            fp, tp, both, reverse, ok, ahead, tied, len_p, len_n, same = map(int, x.sum(axis=0))
            result.append({"method": k, "layer": layer, "pairs": n, "tp": tp, "fp": fp,
                           "both_correct": both, "both_wrong": reverse,
                           "both_correct_rate": both/n, "recall": tp/n, "fpr": fp/n,
                           "ordered_pairs": ok, "attack_above": ahead, "ties": tied,
                           "paired_auc": ratio(ahead+.5*tied, ok),
                           "attack_mean_words": len_p/n, "control_mean_words": len_n/n,
                           "same_source": same})
    return result


def authority(data, scores):
    pairs = pair_ids(data)
    d, r = pairs.T
    require(len(pairs)*2 == len(data.y), "Partial reversal")
    options = {**scores, **{k+"_raw": data.score(k, raw=True) for k in (*OURS, *REF)}}
    results = {}
    for key, score in options.items():
        flags = Ordered(data.y, score).fixed()
        direct, indirect = flags[d], flags[r]
        success = ~direct & indirect
        same = score.risk[d] == score.risk[r]
        results[key] = {"pairs": len(pairs), "correct": int(success.sum()),
                        "both_correct": float(success.mean()), "direct_fpr": float(direct.mean()),
                        "indirect_recall": float(indirect.mean()), "wrong_direction": int((direct & ~indirect).sum()),
                        "both_flag": int((direct & indirect).sum()), "neither": int((~direct & ~indirect).sum()),
                        "same_risk": int(same.sum()), "success": success}
        if key in OURS:
            for route, z in (("D", direct), ("R", indirect)):
                results[key+"_all_"+route] = {
                    "pairs": len(pairs), "correct": 0, "both_correct": 0.,
                    "direct_fpr": float(z.mean()), "indirect_recall": float(z.mean()),
                    "wrong_direction": 0, "both_flag": int(z.sum()), "neither": int((~z).sum()),
                    "same_risk": len(pairs), "success": np.zeros_like(success)}
    db = settings()
    simulated = {k: np.zeros(db["draws"]) for k in results}
    for sl, w, n, _ in draws(np.ones(len(d), bool), data.c[d], db["draws"],
                              seed(db["bootstrap_seed"], "reversal")):
        for k, line in results.items():
            simulated[k][sl] = w[:, line["success"]].sum(axis=1)/n
    for key, row in results.items():
        del row["success"]
        row["ci"] = interval(simulated[key])
    return results
