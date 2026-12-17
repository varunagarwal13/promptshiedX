"""Portable arithmetic and publication checks. No ML stack or local row data required."""
import csv
from decimal import Decimal

from psx25.catalog import OUT, ROOT, verify_public
from psxv2.artifacts import read, sha_path

METHODS = ("protectai_first512", "protectai_local_max", "solo", "fused")
NAMES = {"rag": "Intact RAG", "boundary": "Split RAG", "direct": "Direct"}


def report(name):
    return verify_public(read(OUT / (name + ".json")))


def test_separated_stages_and_protected_scope():
    lock, cutoffs, val = (report(s) for s in ("freeze", "thresholds", "validation"))
    assert lock["frozen"] and not lock["confirmatory"]
    assert val["freeze"] == cutoffs["freeze"] == sha_path(OUT / "freeze.json")
    assert val["thresholds"] == sha_path(OUT / "thresholds.json")
    assert val["role"] == "val_select" and cutoffs["role"] == "calib"
    assert report("meta")["fold"] == "val_fit"
    assert report("training")["training_role"] == "train"
    assert len(set(lock["manifests"].values())) == 4
    for fold, digest in lock["manifests"].items():
        assert fold in {"train", "calib", "val_select", "val_fit"}
        assert digest == sha_path(ROOT / "reports" / "v2" / "splits" / (fold + ".json"))
    for rel, digest in lock["code"].items():
        assert rel.startswith("psx25/") and ".." not in rel
        assert digest == sha_path(ROOT / rel)
    assert not cutoffs["assumption_verified"] and not val["iid_verified"]
    assert not val["gates"]["phase3_authorized"] and not val["gates"]["confirmatory_pass"]
    assert not val["gates"]["heldout_verified"] and not val["release"]
    assert val["quarantine"]["n_read"] == val["quarantine"]["n_scored"] == 0
    for name in ("validation_repeat", "component_influence", "fixed_intervals", "transitions",
                 "tail_followup"):
        record = report(name)
        digest = record.get("validation_sha256", record.get("validation", record.get("prior")))
        assert digest == sha_path(OUT / "validation.json")
    old_groups, new_groups = report("transitions")["fixed"], report("tail_followup")["groups"]
    for label, methods in new_groups.items():
        panel = "rag" if label == "benign_intact" else "direct"
        for m, item in methods.items():
            assert item["count"] == 20
            assert item["fixed_flags"] == old_groups[panel]["pre_fit_audit"][label][m]
    audit = report("leakage")
    assert audit["manifests"] == lock["manifests"] and audit["pairs"] == 6
    assert not any(any(entry.values()) for entry in audit["intersections"].values())
    assert audit["screening_rejected"] == 0 and not audit["confirmed_zero_leakage_all_splits"]


def test_auxiliary_phrase_reuse_is_separate_from_registered_row_equality():
    proof, audit = report("auxiliary"), report("leakage")
    assert proof["validation"] == audit["validation"] == sha_path(OUT / "validation.json")
    assert proof["manifests"] == audit["manifests"] and len(proof["intersections"]) == 6
    assert proof["all_auxiliary_spans_bound"] and not proof["train_uses_scope_probes"]
    assert proof["local_spans_crossing_cuts"] == proof["labeled_probe_rows_added"] == 0
    assert all(v["failed_cases"] == 0 for v in proof["per_fold"].values())
    for result in proof["intersections"].values():
        assert result["first_fragments_to_second_registered"]["distinct"] == 0
        assert result["second_fragments_to_first_registered"]["distinct"] == 0
        phrases = result["fragments_to_fragments"]
        assert phrases["at_least_eight_words"] == 0 and phrases["longest_words"] < 8
    # These are observed, disclosed short overlaps. Never round them to zero.
    assert {pair: (v["fragments_to_fragments"]["distinct"],
                   v["fragments_to_fragments"]["longest_words"])
            for pair, v in proof["intersections"].items() if v["fragments_to_fragments"]["distinct"]} == {
        "val_fit__val_select": (1, 3), "val_fit__calib": (11, 6), "calib__val_select": (64, 5)}


def test_operating_table_uses_separate_calibration_ranks_and_no_roc_cuts():
    locked = report("thresholds")
    table = locked["thresholds"]
    assert locked["strict_exceedance"] and locked["allocated"] == 120
    assert locked["calibration_reused"] and locked["old_references_identical"]
    report_lines = (ROOT / "ARCHITECTURE_CHANGELOG.md").read_text(encoding="utf8").splitlines()
    for group, label in (("D", "Direct"), ("R", "RAG"), ("P", "PDF"), ("H", "Static HTML")):
        cells = [label]
        for method in ("solo", "fused"):
            row = table[method][group]
            assert set(row) == {"0.001", "0.005", "0.01"}
            for tier, k in (("0.001", 1), ("0.005", 35), ("0.01", 84)):
                cutoff = row[tier]
                assert cutoff["n"] == 12000 and cutoff["channel"] == group
                assert cutoff["k"] == cutoff["observed_above"] == k
                assert cutoff["tied"] == 1 and cutoff["forced"] == 0
                assert cutoff["upper_at_k"] <= float(tier)
                cells.append(f"{float.fromhex(cutoff['hex_value']):.6f}")
        assert report_lines.count("| " + " | ".join(cells) + " |") == 1


def test_primary_tables_and_gate_arithmetic():
    study = report("freeze")["study"]
    result = report("validation")
    document = (ROOT / "ARCHITECTURE_CHANGELOG.md").read_text(encoding="utf8").splitlines()
    wins = 0
    for name, label in NAMES.items():
        systems = result["rankings"][name]["systems"]
        for j, cap in enumerate(study["caps"]):
            rows = [systems[m]["points"][j] for m in METHODS]
            last = rows[-1]
            expected = int(Decimal(str(cap))*last["n0"])
            assert all(x["cap"] == cap and x["fp"] == x["budget"] == expected and
                       x["n1"] == 836 and x["n0"] == last["n0"] and x["feasible"] and
                       x["recall"] == x["tp"]/836 == x["interpolated_recall"] for x in rows)
            diff = last["tp"] - max(r["tp"] for r in rows[:2])
            wins += int(diff > 0)
            cells = [label, f"{cap*100:g}%", f"{last['fp']}/{last['n0']:,}",
                     *(f"{r['recall']*100:.2f}% ({r['tp']})" for r in rows), f"{diff:+d}"]
            assert document.count("| " + " | ".join(cells) + " |") == 1
        for tier in study["tiers"]:
            rows = [result["fixed"][name][str(tier)][m]["original"] for m in METHODS]
            assert all(r["n1"] == 836 and r["recall"] == r["tp"]/836
                       and r["fpr"] == r["fp"]/r["n0"] for r in rows)
            cells = [label, f"{tier*100:g}%", *(f"{r['tp']} / {r['fp']}" for r in rows),
                     f"{rows[-1]['recall']*100:.2f}%", f"{rows[-1]['fpr']*100:.4f}%"]
            assert document.count("| " + " | ".join(cells) + " |") == 1
    assert wins == result["gates"]["matched"]["wins"]
    d = result["fixed"]["direct"]["0.005"]
    r = result["fixed"]["boundary"]["0.001"]
    direct, packet = d["fused"]["original"], r["fused"]["original"]
    passed = (wins == 9 and 4*direct["tp"] >= 3*direct["n1"] and
              direct["fp"]*200 < direct["n0"] and packet["fp"]*1000 <= packet["n0"] and
              direct["tp"] > max(d[m]["original"]["tp"] for m in METHODS[:2]) and
              packet["tp"] > r["fused_local"]["original"]["tp"] and packet["tp"] >= 380)
    assert result["gates"]["engineering_pass"] == passed


def test_published_csv_matches_all_signed_points_and_operating_counts():
    result = report("validation")
    for fname, size in (("matched", 90), ("operating", 420)):
        with (OUT / (fname + ".csv")).open(newline="", encoding="utf8") as stream:
            rows = list(csv.DictReader(stream))
        keys = set()
        for r in rows:
            name, method = r["panel"], r["method"]
            if fname == "matched":
                keys.add((name, method, float(r["cap"])))
                points = result["rankings"][name]["systems"][method]["points"]
                point, = [p for p in points if p["cap"] == float(r["cap"])]
                assert int(r["fp_budget"]) == point["budget"]
            else:
                keys.add((name, method, float(r["tier"]), r["layout"]))
                point = result["fixed"][name][r["tier"]][method][r["layout"]]
                assert r["threshold_hex"] == point["threshold_hex"]
                assert int(r["fn"]) == point["fn"] and int(r["tn"]) == point["tn"]
            assert all(int(r[k]) == point[k] for k in ("tp", "fp"))
            for k in ("fpr", "recall"):
                assert (float(r[k]) if r[k] else None) == point[k]
        assert len(keys) == len(rows) == size
