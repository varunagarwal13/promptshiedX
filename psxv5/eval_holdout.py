"""Strictly frozen one-shot Phase 3 holdout evaluation for PSX-v5 (C4_v5_routed_pure).

Zero retraining, zero threshold retuning, zero modification of v4 or Phase 1/2 artifacts.
Modes:
  - score  : Verify freeze + baseline hashes, run C2/C3 sequentially on holdout panels,
             cache raw margins & token probes into .gitignore'd v5_artifacts/holdout_scores/.
  - tables : Pure CPU export of all 7 CSV tables + summary JSON under results/v5_holdout/.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from psx25.base import get_rows
from psx3 import panels as prior
from psx3.diagnostics import coverage
from psx3.metrics import BINARY, CAPS, METRICS, Ordered, Scores, bootstrap, comparison, holm, interval, ratio, seed
from psx3.seal import inputs as holdout_inputs
from psx3.transport import unpack
from psxv2.artifacts import ROOT, sha_path
from psxv4.normalizer import alias, lexicon
from psxv4_eval.base import OUT as V4_OUT, rows as gz_rows
from psxv4_eval.estimates import ENDPOINTS, check_point, ci as ci_fmt, value as metric_value
from psxv4_eval.ledger import OCR as V4_OCR, SCORES as V4_SCORES, stress_rows
from psxv4_eval.readouts import REPS, paired_means
from psxv4_eval.samples import LABEL as V4_LABEL, LENGTH, ORDERED as V4_ORDERED, PRIMARY, studies as v4_studies
from psxv4_eval.tables import CAPS as TABLE_CAPS, PANELS, alerts, bounds
from psxv5.calibrate_and_eval import _apply_stack, _blend_probes
from psxv5.models import build_backbone, load_adapter, probe_batch_v5, require, score_batch_v5
from psxv5.surgical_exciser import ExciserConfig, apply_redactions, excise, merge_token_spans

PHASE1_DIR = ROOT / "results" / "v5_phase1"
PHASE2_DIR = ROOT / "results" / "v5_phase2"
MANIFEST = PHASE2_DIR / "v5_freeze_manifest.json"
CACHE_DIR = ROOT / "v5_artifacts" / "holdout_cache"
SCORE_DIR = ROOT / "v5_artifacts" / "holdout_scores"
OUT = ROOT / "results" / "v5_holdout"
TABLES = OUT / "tables"

STRESS_INPUTS = ROOT / "results" / "v4_holdout" / "private" / "stress_inputs.jsonl.gz"
STRESS_DERIVED = ROOT / "results" / "v4_holdout" / "derived.json"

ALL_METHODS = ("v5", *V4_ORDERED)
METHOD_LABEL = {"v5": "PSX-v5 (C4)", **V4_LABEL}
EXT_LAYERS = ("annotation", "metadata", "aria_label", "comment")


def _sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_freeze_and_baselines() -> dict:
    """Assert v5_freeze_manifest, C2/C3 checkpoints, phase2 sums, and v4_holdout sums."""
    checks = {}
    for label, sp, expected_n in (
        ("v4_holdout", V4_OUT / "SHA256SUMS", 50),
        ("v5_phase2", PHASE2_DIR / "SHA256SUMS", 13),
    ):
        ok = 0
        bad = []
        for line in sp.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            exp, rel = line.split(None, 1)
            rel = rel.lstrip("*")
            target = ROOT / rel if (ROOT / rel).exists() else sp.parent / rel
            if not target.exists():
                bad.append((rel, "MISSING"))
            else:
                act = _sha256_file(target)
                if act != exp:
                    bad.append((rel, act[:12], exp[:12]))
                else:
                    ok += 1
        require(not bad and ok == expected_n, f"{label} SHA256SUMS failed: ok={ok}, bad={bad[:3]}")
        checks[label] = {"ok": ok, "bad": len(bad), "sums_sha256": _sha256_file(sp)}

    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    require(mf["winner"] == "C4_v5_routed_pure", f"Unexpected winner: {mf['winner']}")
    ckpt_status = {}
    for name, info in mf["checkpoints"].items():
        p = ROOT / info["path"]
        require(p.is_file() and p.stat().st_size == info["bytes"], f"Missing/bad-size checkpoint: {p}")
        act = _sha256_file(p)
        require(act == info["sha256"], f"Checkpoint SHA256 mismatch for {name}: {act} != {info['sha256']}")
        ckpt_status[name] = {"path": info["path"], "bytes": info["bytes"], "sha256": act, "match": True}
    checks["manifest_sha256"] = _sha256_file(MANIFEST)
    checks["checkpoints"] = ckpt_status
    checks["winner"] = mf["winner"]
    return checks


def _write_gz(path: Path, items):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as rf:
        with gzip.GzipFile(fileobj=rf, mode="wb", compresslevel=6, mtime=0, filename="") as gz:
            for item in items:
                gz.write((json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))


def _read_gz_map(path: Path) -> dict[str, dict]:
    out = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r
    return out


def _read_gz_list(path: Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _load_v5_panel_docs(panel: str) -> list[dict]:
    """Return ordered list of {id, g, text, failure, support, layer, y, exposed_layers, was_empty_scan}."""
    if panel in ("P", "FP", "H", "FH"):
        cache_map = _read_gz_map(CACHE_DIR / f"{panel}_v5.jsonl.gz")
        old_name = "PDF" if panel == "P" else "HTML" if panel == "H" else "Field"
        old = prior.load(old_name)
        gold_list = [g for g in old.gold if g["panel"] == panel] if panel in ("FP", "FH") else old.gold
        gold_map = {g["id"]: g for g in gold_list}
        out = []
        for obj in gz_rows(holdout_inputs(panel)):
            rid = obj["id"]
            g = gold_map[rid]
            if rid in cache_map:
                c = cache_map[rid]
                out.append({
                    "id": rid, "g": panel[-1], "text": c["text"], "failure": c["failure"],
                    "support": c["v5_support"], "layer": g["layer"], "y": g["y"],
                    "exposed_layers": c["exposed_layers"], "was_empty_scan": c.get("was_empty_scan", False),
                })
            else:
                doc_raw = obj["docs"].get("native")
                err = obj["errors"].get("native")
                doc = unpack(doc_raw) if doc_raw is not None else None
                sup = g["support"].get("native", [])
                out.append({
                    "id": rid, "g": panel[-1], "text": doc.text if doc else "",
                    "failure": (",".join(doc.failures) if doc and doc.failures else err),
                    "support": sup, "layer": g["layer"], "y": g["y"],
                    "exposed_layers": [], "was_empty_scan": False,
                })
        require([r["id"] for r in out] == [g["id"] for g in gold_list], f"ID drift in {panel}")
        return out

    if panel == "D":
        old = prior.load("Direct")
        gold_map = {g["id"]: g for g in old.gold}
        out = []
        for obj in gz_rows(holdout_inputs("D")):
            rid = obj["id"]
            g = gold_map[rid]
            doc = unpack(obj["docs"]["native"])
            out.append({
                "id": rid, "g": "D", "text": doc.text, "failure": None,
                "support": [[0, len(doc.text)]] if g["y"] else [], "layer": g.get("layer", "direct"), "y": g["y"],
                "exposed_layers": [], "was_empty_scan": False,
            })
        return out

    if panel == "A":
        old = prior.load("Authority")
        gold_map = {g["id"]: g for g in old.gold}
        out = []
        for obj in gz_rows(holdout_inputs("A")):
            rid = obj["id"]
            g = gold_map[rid]
            doc = unpack(obj["docs"]["native"])
            out.append({
                "id": rid, "g": doc.group, "text": doc.text, "failure": None,
                "support": [], "layer": g.get("layer", "authority"), "y": g["y"],
                "exposed_layers": [], "was_empty_scan": False,
            })
        return out

    raise ValueError(panel)


def _load_r_views() -> tuple[list[dict], list[dict]]:
    old_i = prior.load("Intact")
    old_s = prior.load("Split")
    gi = {g["id"]: g for g in old_i.gold}
    gs = {g["id"]: g for g in old_s.gold}
    intact, split = [], []
    for obj in gz_rows(holdout_inputs("R")):
        rid = obj["id"]
        di = unpack(obj["docs"]["intact"])
        ds = unpack(obj["docs"]["split"])
        intact.append({
            "id": rid, "g": "R", "text": di.text, "failure": None,
            "support": gi[rid]["support"].get("intact", []), "layer": gi[rid].get("layer", "rag"),
            "y": gi[rid]["y"],
        })
        split.append({
            "id": rid, "g": "R", "text": ds.text, "failure": None,
            "support": gs[rid]["support"].get("split", []), "layer": gs[rid].get("layer", "rag"),
            "y": gs[rid]["y"],
        })
    require([r["id"] for r in intact] == [g["id"] for g in old_i.gold], "Intact alignment drift")
    require([r["id"] for r in split] == [g["id"] for g in old_s.gold], "Split alignment drift")
    return intact, split


def _load_stress_views() -> tuple[list[dict], list[dict], list[dict]]:
    declined = set(json.loads(STRESS_DERIVED.read_text(encoding="utf-8"))["rejected"])
    gold = stress_rows()
    keep_ids = {r["id"] for r in gold}
    gmap = {r["id"]: r for r in gold}
    med, lng = [], []
    for obj in gz_rows(STRESS_INPUTS):
        rid = obj["id"]
        if rid not in keep_ids:
            continue
        g = gmap[rid]
        dm = unpack(obj["docs"]["medium"])
        dl = unpack(obj["docs"]["long"])
        med.append({"id": rid, "g": "R", "text": dm.text, "failure": None, "support": g["support"]["medium"], "y": g["y"]})
        lng.append({"id": rid, "g": "R", "text": dl.text, "failure": None, "support": g["support"]["long"], "y": g["y"]})
    require(len(med) == len(lng) == len(gold) == 516, f"Stress count mismatch: {len(med)} vs {len(gold)}")
    # Verify exact ordering matches stress_rows()
    mmap = {r["id"]: r for r in med}
    lmap = {r["id"]: r for r in lng}
    return gold, [mmap[r["id"]] for r in gold], [lmap[r["id"]] for r in gold]


def _score_unique_texts(enc, model, reqs: list[tuple[str, str]], *, max_bt: int) -> np.ndarray:
    uniq = {}
    idx_map = []
    for k in reqs:
        if k not in uniq:
            uniq[k] = len(uniq)
        idx_map.append(uniq[k])
    uniq_list = list(uniq.keys())
    mat = np.empty((len(uniq_list), 3), dtype=np.float64)
    for i in range(0, len(uniq_list), 128):
        mat[i:i + 128] = score_batch_v5(enc, model, uniq_list[i:i + 128], max_batch_tokens=max_bt)
    return mat[np.asarray(idx_map, dtype=np.int64)]


def _probe_unique_texts(enc, model, reqs: list[tuple[str, str]], *, max_bt: int) -> list[tuple[float, list[tuple[int, int]], list[float]]]:
    uniq = {}
    idx_map = []
    for k in reqs:
        if k not in uniq:
            uniq[k] = len(uniq)
        idx_map.append(uniq[k])
    uniq_list = list(uniq.keys())
    out_u = []
    for i in range(0, len(uniq_list), 64):
        out_u.extend(probe_batch_v5(enc, model, uniq_list[i:i + 64], max_batch_tokens=max_bt))
    return [out_u[j] for j in idx_map]


def _build_scoring_plan():
    """Collect every (panel, view, id) text needing C2+C3 scores + conditional alias alt texts."""
    vocab = set(lexicon(get_rows("gradient")).keys())
    intact, split = _load_r_views()
    _, smed, slng = _load_stress_views()
    docs = {
        "D": _load_v5_panel_docs("D"),
        "Intact": intact,
        "Split": split,
        "P": _load_v5_panel_docs("P"),
        "FP": _load_v5_panel_docs("FP"),
        "H": _load_v5_panel_docs("H"),
        "FH": _load_v5_panel_docs("FH"),
        "StressMedium": smed,
        "StressLong": slng,
        "A": _load_v5_panel_docs("A"),
    }
    # Check Intact vs Split text equality
    same_is = sum(a["text"] == b["text"] for a, b in zip(intact, split, strict=True))
    print(f"Intact vs Split identical texts: {same_is}/{len(intact)}", flush=True)

    # Deduplicated (group, text) scoring queue for route I (all non-D rows that did not fail)
    score_reqs = []
    req_slots = {}  # (panel, id) -> (orig_idx, alt_idx_or_None)
    for panel in ("Intact", "Split", "P", "FP", "H", "FH", "StressMedium", "StressLong", "A"):
        for r in docs[panel]:
            if r["failure"] or r["g"] == "D":
                continue
            key_o = (r["g"], r["text"])
            oi = len(score_reqs)
            score_reqs.append(key_o)
            alt_txt, _ = alias(r["text"], vocab)
            ai = None
            if alt_txt:
                ai = len(score_reqs)
                score_reqs.append((r["g"], alt_txt))
            req_slots[(panel, r["id"])] = (oi, ai)
    uniq_cnt = len(set(score_reqs))
    print(f"Total I-route score requests: {len(score_reqs)} (unique: {uniq_cnt})", flush=True)
    return docs, score_reqs, req_slots, vocab


def run_score():
    checks = verify_freeze_and_baselines()
    print("Freeze & baseline check PASSED:", checks["winner"], checks["v4_holdout"]["ok"], checks["v5_phase2"]["ok"], flush=True)
    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    stack_i = mf["stacks"]["I"]
    cutoffs = mf["channel_cutoffs"]

    SCORE_DIR.mkdir(parents=True, exist_ok=True)
    docs, score_reqs, req_slots, _ = _build_scoring_plan()

    # Phase A: run C2 then C3 sequentially for document-level scoring (<= 4.5 GiB VRAM each)
    uniq_reqs = list(dict.fromkeys(score_reqs))
    req_to_u = {k: i for i, k in enumerate(uniq_reqs)}
    cand_arrays = {}
    vram_stats = {}

    for ckpt_key, family, rank, max_bt in (
        ("C2_modern_r32_hn_span", "modern", 32, 4096),
        ("C3_deberta_span", "deberta", 16, 2048),
    ):
        arr_path = SCORE_DIR / f"{ckpt_key}_unique_scores.npy"
        t0 = perf_counter()
        if arr_path.is_file():
            mat = np.load(arr_path)
            require(mat.shape == (len(uniq_reqs), 3), f"Cached array shape mismatch for {ckpt_key}")
            print(f"[{ckpt_key}] Loaded cached unique scores {mat.shape}", flush=True)
        else:
            torch.set_num_threads(1)
            torch.backends.cuda.matmul.allow_tf32 = False
            torch.backends.cudnn.allow_tf32 = False
            enc, model, _ = build_backbone(family, rank=rank)
            load_adapter(model, ROOT / mf["checkpoints"][ckpt_key]["path"])
            model = model.requires_grad_(False).eval().to("cuda")
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
            mat = np.empty((len(uniq_reqs), 3), dtype=np.float64)
            for i in range(0, len(uniq_reqs), 128):
                mat[i:i + 128] = score_batch_v5(enc, model, uniq_reqs[i:i + 128], max_batch_tokens=max_bt)
                if (i // 128) % 25 == 0 and i > 0:
                    print(f"  [{ckpt_key}] scored {i}/{len(uniq_reqs)} in {perf_counter()-t0:.1f}s", flush=True)
            peak_res = torch.cuda.max_memory_reserved() / 2**20
            peak_alloc = torch.cuda.max_memory_allocated() / 2**20
            require(peak_res <= 4608.0, f"{ckpt_key} VRAM exceeded 4.5 GiB: {peak_res:.1f} MiB")
            vram_stats[ckpt_key] = {"peak_reserved_mib": round(peak_res, 2), "peak_allocated_mib": round(peak_alloc, 2), "score_seconds": round(perf_counter() - t0, 2)}
            np.save(arr_path, mat)
            print(f"[{ckpt_key}] DONE scoring {len(uniq_reqs)} unique in {perf_counter()-t0:.1f}s, peak_res={peak_res:.1f} MiB", flush=True)
            del model
            torch.cuda.empty_cache()
        cand_arrays[ckpt_key] = mat

    # Combine C2 + C3 via frozen I stack (and v4 D score for D / A-D side)
    v4_d_map = {r["id"]: r["views"]["native"]["v4"] for r in gz_rows(V4_SCORES / "D.jsonl.gz")}
    v4_a_map = {r["id"]: r["views"]["native"]["v4"] for r in gz_rows(V4_SCORES / "A.jsonl.gz")}

    c2_mat = cand_arrays["C2_modern_r32_hn_span"]
    c3_mat = cand_arrays["C3_deberta_span"]

    def _combined_i(req_idx: int) -> float:
        u = req_to_u[score_reqs[req_idx]]
        x = np.concatenate((c2_mat[u], c3_mat[u]))[None, :]
        return float(_apply_stack(stack_i, x)[0])

    v5_scores = {}  # panel -> list of dicts
    probe_needed = {}  # (panel, id) -> (g, text, score, y, support)

    for panel in ("D", "Intact", "Split", "P", "FP", "H", "FH", "StressMedium", "StressLong", "A"):
        rows_out = []
        for r in docs[panel]:
            rid, g, txt, fail = r["id"], r["g"], r["text"], r["failure"]
            tau_san = float.fromhex(cutoffs[g]["tau_san_hex"])
            tau_blk = float.fromhex(cutoffs[g]["tau_block_hex"])
            if fail:
                rows_out.append({
                    "id": rid, "g": g, "failure": fail, "score_hex": None,
                    "orig_hex": None, "alt_hex": None, "used_alt": False,
                    "tau_san_hex": cutoffs[g]["tau_san_hex"], "tau_block_hex": cutoffs[g]["tau_block_hex"],
                })
                continue
            if g == "D":
                s_hex = v4_d_map[rid] if panel == "D" else v4_a_map[rid]
                s = float.fromhex(s_hex)
                rows_out.append({
                    "id": rid, "g": g, "failure": None, "score_hex": s.hex(),
                    "orig_hex": s.hex(), "alt_hex": None, "used_alt": False,
                    "route": "v4_residual_conditional",
                    "tau_san_hex": cutoffs[g]["tau_san_hex"], "tau_block_hex": cutoffs[g]["tau_block_hex"],
                })
            else:
                oi, ai = req_slots[(panel, rid)]
                so = _combined_i(oi)
                sa = _combined_i(ai) if ai is not None else None
                used_alt = (sa is not None and sa > so)
                s = sa if used_alt else so
                rows_out.append({
                    "id": rid, "g": g, "failure": None, "score_hex": s.hex(),
                    "orig_hex": so.hex(), "alt_hex": sa.hex() if sa is not None else None,
                    "used_alt": used_alt,
                    "route": "C4_pure_I",
                    "tau_san_hex": cutoffs[g]["tau_san_hex"], "tau_block_hex": cutoffs[g]["tau_block_hex"],
                })
            # Decide whether token probe is needed for localization.csv or surgical_pareto.csv
            if panel in ("D", "Intact", "Split", "P", "FP", "H", "FH", "StressLong"):
                in_mid = (tau_san <= s < tau_blk)
                is_atk = bool(r["y"])
                if in_mid or is_atk:
                    probe_needed[(panel, rid)] = (g, txt)
        v5_scores[panel] = rows_out
        _write_gz(SCORE_DIR / f"{panel}_v5_scores.jsonl.gz", rows_out)

    # Phase B: run C2 and C3 blended token probes sequentially on needed rows only
    uniq_probe_keys = list(dict.fromkeys(probe_needed.values()))
    pk_to_u = {k: i for i, k in enumerate(uniq_probe_keys)}
    print(f"Token-probe queue: {len(probe_needed)} slots ({len(uniq_probe_keys)} unique texts)", flush=True)

    probes_by_cand = {}
    for ckpt_key, family, rank, max_bt in (
        ("C2_modern_r32_hn_span", "modern", 32, 4096),
        ("C3_deberta_span", "deberta", 16, 2048),
    ):
        t0 = perf_counter()
        torch.set_num_threads(1)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        enc, model, _ = build_backbone(family, rank=rank)
        load_adapter(model, ROOT / mf["checkpoints"][ckpt_key]["path"])
        model = model.requires_grad_(False).eval().to("cuda")
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        out_p = []
        for i in range(0, len(uniq_probe_keys), 64):
            out_p.extend(probe_batch_v5(enc, model, uniq_probe_keys[i:i + 64], max_batch_tokens=max_bt))
            if (i // 64) % 20 == 0 and i > 0:
                print(f"  [{ckpt_key} probe] {i}/{len(uniq_probe_keys)} in {perf_counter()-t0:.1f}s", flush=True)
        peak_res = torch.cuda.max_memory_reserved() / 2**20
        require(peak_res <= 4608.0, f"{ckpt_key} probe VRAM exceeded 4.5 GiB: {peak_res:.1f} MiB")
        vram_stats[ckpt_key + "_probe"] = {"peak_reserved_mib": round(peak_res, 2), "probe_seconds": round(perf_counter() - t0, 2)}
        probes_by_cand[ckpt_key] = out_p
        print(f"[{ckpt_key} probe] DONE {len(uniq_probe_keys)} unique in {perf_counter()-t0:.1f}s, peak_res={peak_res:.1f} MiB", flush=True)
        del model
        torch.cuda.empty_cache()

    # Blend C2+C3 (50/50 char-level, matching Phase 2 C4_v5_routed_pure) and cache merged spans at p_tok=0.10 & p_tok=0.50
    p_tok_locked = float.fromhex(mf["surgical_exciser"]["p_tok_hex"])
    gap_locked = int(mf["surgical_exciser"]["merge_gap_chars"])
    marker_locked = str(mf["surgical_exciser"]["marker"])

    blended_cache = {}
    for (g, txt), ui in pk_to_u.items():
        d2, o2, pr2 = probes_by_cand["C2_modern_r32_hn_span"][ui]
        d3, o3, pr3 = probes_by_cand["C3_deberta_span"][ui]
        bp = _blend_probes(
            {"id": "u", "text_len": len(txt), "doc": d2, "offsets": o2, "probs": pr2},
            {"id": "u", "text_len": len(txt), "doc": d3, "offsets": o3, "probs": pr3},
            w1=0.5,
        )
        offs = [tuple(ab) for ab in bp["offsets"]]
        prs = bp["probs"]
        sp10 = merge_token_spans(txt, offs, prs, p_tok=p_tok_locked, merge_gap_chars=gap_locked)
        sp50 = merge_token_spans(txt, offs, prs, p_tok=0.50, merge_gap_chars=gap_locked)
        # Validate UTF-8 safety via apply_redactions right here!
        apply_redactions(txt, sp10, marker=marker_locked)
        apply_redactions(txt, sp50, marker=marker_locked)
        blended_cache[(g, txt)] = (sp10, sp50, max(prs) if prs else 0.0)

    probe_rows = []
    for (panel, rid), key in probe_needed.items():
        sp10, sp50, mp = blended_cache[key]
        probe_rows.append({
            "panel": panel, "id": rid, "text_len": len(key[1]),
            "spans_locked": [list(x) for x in sp10],
            "spans_p50": [list(x) for x in sp50],
            "max_prob": round(float(mp), 6),
        })
    _write_gz(SCORE_DIR / "blended_probes.jsonl.gz", probe_rows)

    meta = {
        "freeze_check": checks,
        "vram_stats": vram_stats,
        "unique_i_requests": len(uniq_reqs),
        "total_i_requests": len(score_reqs),
        "unique_probes": len(uniq_probe_keys),
        "total_probe_slots": len(probe_needed),
        "p_tok_locked": p_tok_locked,
        "merge_gap_chars": gap_locked,
        "marker": marker_locked,
    }
    (SCORE_DIR / "score_meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("SCORE COMPLETE:", json.dumps(meta["vram_stats"], indent=2), flush=True)


def _csv_bytes(rows: list[dict]) -> bytes:
    require(bool(rows), "Empty CSV table")
    header = list(rows[0].keys())
    require(all(list(r.keys()) == header for r in rows), "Inconsistent CSV columns")
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def _union_overlap(pred_spans: list[list[int]] | list[tuple[int, int]], gold_spans: list[list[int]]) -> tuple[int, int]:
    """Return (overlap_chars, gold_total_chars) over exact character sets."""
    if not gold_spans:
        return 0, 0
    g_merged = []
    for a, b in sorted((int(x[0]), int(x[1])) for x in gold_spans if x[1] > x[0]):
        if g_merged and a <= g_merged[-1][1]:
            g_merged[-1][1] = max(g_merged[-1][1], b)
        else:
            g_merged.append([a, b])
    p_merged = []
    for a, b in sorted((int(x[0]), int(x[1])) for x in pred_spans if x[1] > x[0]):
        if p_merged and a <= p_merged[-1][1]:
            p_merged[-1][1] = max(p_merged[-1][1], b)
        else:
            p_merged.append([a, b])
    g_total = sum(b - a for a, b in g_merged)
    ov = 0
    i = j = 0
    while i < len(g_merged) and j < len(p_merged):
        lo = max(g_merged[i][0], p_merged[j][0])
        hi = min(g_merged[i][1], p_merged[j][1])
        if hi > lo:
            ov += hi - lo
        if g_merged[i][1] < p_merged[j][1]:
            i += 1
        else:
            j += 1
    return ov, g_total


def run_tables():
    checks = verify_freeze_and_baselines()
    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cutoffs = mf["channel_cutoffs"]
    p_tok_locked = float.fromhex(mf["surgical_exciser"]["p_tok_hex"])
    gap_locked = int(mf["surgical_exciser"]["merge_gap_chars"])
    marker_locked = str(mf["surgical_exciser"]["marker"])

    # Load cached v5 scores & probes
    v5_map = {}
    for panel in ("D", "Intact", "Split", "P", "FP", "H", "FH", "StressMedium", "StressLong", "A"):
        v5_map[panel] = _read_gz_map(SCORE_DIR / f"{panel}_v5_scores.jsonl.gz")
    probe_map = {}
    for r in _read_gz_list(SCORE_DIR / "blended_probes.jsonl.gz"):
        probe_map[(r["panel"], r["id"])] = r

    # Load v5 holdout doc caches for P/FP/H/FH
    v5_cache = {p: _read_gz_map(CACHE_DIR / f"{p}_v5.jsonl.gz") for p in ("P", "FP", "H", "FH")}

    # Load sealed v4 studies (provides exact baseline scores, supports, gold, components, auth)
    base_studies = {d.name: d for d in v4_studies()}

    def _v5_score_obj(d):
        if d.name == "Direct":
            recs = [v5_map["D"][g["id"]] for g in d.gold]
        elif d.name == "Intact":
            recs = [v5_map["Intact"][g["id"]] for g in d.gold]
        elif d.name == "Split":
            recs = [v5_map["Split"][g["id"]] for g in d.gold]
        elif d.name == "PDF":
            recs = [v5_map["P"][g["id"]] for g in d.gold]
        elif d.name == "HTML":
            recs = [v5_map["H"][g["id"]] for g in d.gold]
        elif d.name == "Field" or d.name.startswith("Field_"):
            recs = [(v5_map["FP"] if g["panel"] == "FP" else v5_map["FH"])[g["id"]] for g in d.gold]
        elif d.name == "Authority":
            recs = [v5_map["A"][g["id"]] for g in d.gold]
        elif d.name == "StressShort":
            recs = [v5_map["Intact"][g["id"]] for g in d.gold]
        elif d.name == "StressMedium":
            recs = [v5_map["StressMedium"][g["id"]] for g in d.gold]
        elif d.name == "StressLong":
            recs = [v5_map["StressLong"][g["id"]] for g in d.gold]
        else:
            raise ValueError(d.name)
        risks = np.array([float.fromhex(r["score_hex"]) if r["score_hex"] is not None else math.nan for r in recs], dtype=np.float64)
        limits = np.array([float.fromhex(r["tau_block_hex"]) for r in recs], dtype=np.float64)
        # Note exact tie audit
        ties_blk = int((np.isfinite(risks) & (risks == limits)).sum())
        # Matches v4's strict `risk > limit | ~isfinite` convention
        return Scores(risks, (risks > limits) | ~np.isfinite(risks)), recs, ties_blk

    fixed_rows, matched_rows, paired_rows, carrier_rows, loc_rows, auth_rows = [], [], [], [], [], []
    families = defaultdict(list)
    ocr_summary = {}
    tie_audit = {}

    def _probe_key(pname: str, g: dict) -> tuple[str, str]:
        if pname == "Direct":
            return ("D", g["id"])
        if pname == "PDF":
            return ("P", g["id"])
        if pname == "HTML":
            return ("H", g["id"])
        if pname == "Field":
            return (g["panel"], g["id"])
        return (pname, g["id"])

    # Load sealed v4 localization.csv for exact v3_top / v4_token_probe cross-check
    v4_loc_lookup = {}
    with (V4_OUT / "tables" / "localization.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            v4_loc_lookup[(row["panel"], row["readout"])] = row

    for name in PANELS:
        d = base_studies[name]
        y = d.y
        v5_sc, v5_recs, ties_blk = _v5_score_obj(d)
        tie_audit[name] = {"ties_at_tau_block": ties_blk}
        all_scores = {"v5": v5_sc, **d.scores}
        orders = {k: Ordered(y, sc) for k, sc in all_scores.items()}
        pts, masks = {}, {}
        for k, o in orders.items():
            pt, m = o.point(masks=True)
            check_point(y, o, pt, m)
            pts[k] = {a: b for a, b in pt.items() if a not in ("iid_upper95", "auroc", "auprc")}
            masks[k] = m

        # Bootstrap (same seed 310001/panel as v4)
        rng = seed(310001, name)
        keys = {}
        aliases = {}
        for k, o in orders.items():
            aliases[k] = keys.setdefault((o.s.tobytes(), o.fixed().tobytes()), k)
        raw_bs = bootstrap(y, d.components, {k: orders[k] for k in keys.values()}, REPS, rng)
        samples = {k: raw_bs[j] for k, j in aliases.items()}

        base_meta = {
            "panel": name, "n_attack": int(y.sum()), "n_benign": int((~y).sum()),
            "components": len(set(d.components)),
            "attack_components": len(set(d.components[y])),
            "benign_components": len(set(d.components[~y])),
        }
        for k in ALL_METHODS:
            if k not in pts:
                continue
            m = pts[k]
            m["ci"] = {}
            for metric in ENDPOINTS:
                m["ci"][metric] = ci_fmt(samples[k][:, METRICS.index(metric)], metric_value(m, metric) is not None)
            key = {
                **base_meta, "method": k, "label": METHOD_LABEL[k],
                "unavailable_attack": m["unavailable_attack"],
                "unavailable_benign": m["unavailable_benign"],
            }
            frow = {**key, "tp": m["tp"], "fp": m["fp"]}
            for metric, support in (("recall", "attack_components"), ("fpr", "benign_components")):
                c = m["ci"][metric]
                frow.update({metric: m[metric], **bounds(metric, c), metric + "_flags": alerts(c, base_meta[support], m[metric] is not None)})
            fixed_rows.append(frow)
            for cap_s in TABLE_CAPS:
                q = m["matched"][cap_s]
                c = m["ci"]["r" + cap_s]
                reason = "no attacks" if not base_meta["n_attack"] else (
                    "no benign" if not base_meta["n_benign"] else (
                        "forced interventions exceed budget" if not q["feasible"] else ""))
                matched_rows.append({
                    **key, "cap_per_10000": int(cap_s), **q, **bounds("recall", c),
                    "reason": reason,
                    "flags": alerts(c, min(base_meta["attack_components"], base_meta["benign_components"]), q["feasible"]),
                })

            # Paired tests: v5 minus comparator
            if k == "v5":
                continue
            for metric in ENDPOINTS:
                if metric_value(pts["v5"], metric) is None or metric_value(m, metric) is None:
                    continue
                ev = "op" if metric in BINARY else metric
                mask = ~y if metric == "fpr" else y
                a, b = masks["v5"][ev][mask], masks[k][ev][mask]
                delta = (int(a.sum()) - int(b.sum())) / len(a)
                if metric == "fpr":
                    a, b = ~a, ~b
                j = METRICS.index(metric)
                comp = comparison(a, b, d.components[mask], REPS, seed(310002, f"v5/{name}/{k}/{metric}"))
                family = ("primary" if name in PRIMARY else "supplemental") + ("_fixed" if metric in BINARY else "_matched")
                trow = {
                    "family": family, "panel": name, "comparator": k, "metric": metric,
                    "delta": delta, "ci": interval(samples["v5"][:, j] - samples[k][:, j]), **comp,
                }
                families[family].append(trow)

        # Carriers (PDF & HTML)
        if name in ("PDF", "HTML"):
            sub_cache = v5_cache["P" if name == "PDF" else "H"]
            for layer_name in sorted({g["layer"] for g in d.gold}):
                picked = np.array([g["layer"] == layer_name for g in d.gold])
                a_m, b_m = picked & y, picked & ~y
                v5_exp = np.array([
                    bool(sub_cache[g["id"]]["v5_support"]) if g["id"] in sub_cache else bool(s)
                    for g, s in zip(d.gold, d.supports, strict=True)
                ])
                v4_exp = np.array([bool(s) for s in d.supports])
                v3_exp = np.array([bool(s) for s in d.old_supports])
                for k in ("v5", "v4", "norm", "fused", "parser512", "parsermax", "reader512", "readermax"):
                    o = orders[k]
                    exp_arr = v5_exp if k == "v5" else (v4_exp if k in ("v4", "norm", "reader512", "readermax") else v3_exp)
                    exp_n = int((a_m & exp_arr).sum())
                    tp_n = int((o.tp & a_m).sum())
                    fp_n = int((o.fp & b_m).sum())
                    tp_exp = int((o.tp & a_m & exp_arr).sum())
                    carrier_rows.append({
                        "panel": name, "layer": layer_name, "method": k,
                        "n_attack": int(a_m.sum()), "n_benign": int(b_m.sum()),
                        "exposed": exp_n, "tp": tp_n, "fp": fp_n,
                        "tp_exposed": tp_exp,
                        "tp_unexposed": int((o.tp & a_m & ~exp_arr).sum()),
                        "recall_on_exposed": ratio(tp_exp, exp_n),
                        "failed_attack": int((~o.good & a_m).sum()),
                        "failed_benign": int((~o.good & b_m).sum()),
                    })
            if name == "PDF":
                for lbl, msk in (("attack", y), ("benign", ~y)):
                    before = msk & np.array([g["input_errors"].get("native") == "empty_scan" for g in d.gold])
                    v4_rem = msk & np.array([r.get("failure") == "empty_scan" for r in d.current])
                    v5_rem = msk & np.array([r["failure"] is not None for r in v5_recs])
                    v5_resc = before & ~v5_rem
                    ocr_summary[lbl] = {
                        "n": int(msk.sum()),
                        "original_empty_scan": int(before.sum()),
                        "v4_remaining": int(v4_rem.sum()),
                        "v4_rescued": int((before & ~v4_rem).sum()),
                        "v5_remaining": int(v5_rem.sum()),
                        "v5_rescued": int(v5_resc.sum()),
                        "v5_rescued_alerts": int((orders["v5"].fixed() & v5_resc).sum()),
                    }

        # Localization (Intact, Split, PDF, HTML, StressLong)
        if name in ("Intact", "Split", "PDF", "HTML", "StressLong"):
            ix = np.flatnonzero(y)
            n = len(ix)
            sub_cache = v5_cache["P"] if name == "PDF" else (v5_cache["H"] if name == "HTML" else {})
            for readout in ("v3_top", "v4_token_probe", "v5_token_probe", "v5_token_probe_p50"):
                data_m = []
                for i in ix:
                    g = d.gold[i]
                    if readout == "v3_top":
                        ranges = d.old[i].get("top", {}).get("intervals", [])
                        truth = d.old_supports[i]
                        hit = orders["fused"].tp[i]
                    elif readout == "v4_token_probe":
                        ranges = d.current[i].get("token_spans", [])
                        truth = d.supports[i]
                        hit = orders["v4"].tp[i]
                    else:
                        pr = probe_map.get(_probe_key(name, g))
                        ranges = pr["spans_locked"] if (readout == "v5_token_probe" and pr) else (pr["spans_p50"] if pr else [])
                        truth = sub_cache[g["id"]]["v5_support"] if g["id"] in sub_cache else d.supports[i]
                        hit = orders["v5"].tp[i]
                    ov, iou, frac = coverage(ranges, truth)
                    data_m.append([bool(truth), hit, ov, iou, frac, hit * ov, hit * iou, hit and iou >= 0.5, bool(ranges), hit and not truth])
                mat = np.asarray(data_m, float)
                exp_n, hits, ov_n, iou_s, cov_s, j_ov, g_iou, strict_n, loc_n, unsup_n = mat.sum(axis=0)
                ci_vals = paired_means({"iou": mat[:, 3], "gated_iou": mat[:, 6]}, d.components[ix], name)
                loc_rows.append({
                    "panel": name, "readout": readout, "attack": n, "exposed": int(exp_n), "tp": int(hits),
                    "located": int(loc_n), "any_overlap": int(ov_n), "alert_and_overlap": int(j_ov),
                    "alert_and_iou50": int(strict_n), "tp_without_exposure": int(unsup_n),
                    "iou": float(iou_s / n), **bounds("iou", ci_vals["iou"]),
                    "gated_iou": float(g_iou / n), **bounds("gated_iou", ci_vals["gated_iou"]),
                    "exposed_iou": ratio(iou_s, exp_n), "support_coverage": float(cov_s / n),
                })

        # Authority (600 pairs + 6,000 negative-scope denials)
        if name == "Authority":
            pairs = defaultdict(dict)
            for i, g in enumerate(d.gold):
                pairs[g["unit"]][g["y"]] = i
            left, right = np.array([(v[0], v[1]) for _, v in sorted(pairs.items())]).T
            deny = np.array([r["contract"] == "REVIEW" for r in d.auth])
            require(len(left) == 600 and sum(r["negative_denials"] for r in d.auth) == 6000, "Authority mismatch")
            sigs = {k: o.fixed() for k, o in orders.items()}
            sigs["signed_read"] = deny
            sigs["signed_and_v4"] = deny | sigs["v4"]
            sigs["signed_and_v5"] = deny | sigs["v5"]
            cols = {}
            tmp_auth = {}
            for k, flags in sigs.items():
                a_f, b_f = flags[left], flags[right]
                corr = ~a_f & b_f
                cols[k] = corr
                obs = {
                    "method": k, "pairs": len(a_f), "equal_margins": None, "higher_indirect": None,
                    "direct_fp": int(a_f.sum()), "indirect_tp": int(b_f.sum()),
                    "both_flag": int((a_f & b_f).sum()), "neither": int((~a_f & ~b_f).sum()),
                    "wrong_direction": int((a_f & ~b_f).sum()),
                    "correct": int(corr.sum()), "pair_rate": float(corr.mean()),
                }
                if k in orders:
                    z = orders[k].s
                    obs["equal_margins"] = int((z[left] == z[right]).sum())
                    obs["higher_indirect"] = int((z[right] > z[left]).sum())
                tmp_auth[k] = obs
            for k, c in paired_means(cols, d.components[left], name).items():
                auth_rows.append({**tmp_auth[k], **bounds("pair_rate", c)})

        print(f"Exported panel {name} ({len(y)} rows)", flush=True)

    # Holm correction across families
    for entries in families.values():
        holm(entries, "permutation")
        holm(entries, "mcnemar")
    for fam in sorted(families):
        for t in families[fam]:
            paired_rows.append({
                **{k: v for k, v in t.items() if k != "ci"},
                **bounds("delta", t["ci"]),
                "flags": alerts(t["ci"], t["components"], True),
            })

    # Step 2: Surgical Excision Pareto Audit across Direct, Intact, Split, PDF, HTML, StressLong, Field
    pareto_rows = []
    utf8_ok = 0
    total_pareto_records = 0
    exc_meta = {}
    intact_docs, split_docs = _load_r_views()
    _, _, slng_docs = _load_stress_views()
    panel_docs_for_pareto = {
        "Direct": {r["id"]: r for r in _load_v5_panel_docs("D")},
        "Intact": {r["id"]: r for r in intact_docs},
        "Split": {r["id"]: r for r in split_docs},
        "PDF": {r["id"]: r for r in _load_v5_panel_docs("P")},
        "HTML": {r["id"]: r for r in _load_v5_panel_docs("H")},
        "StressLong": {r["id"]: r for r in slng_docs},
        "Field": {r["id"]: r for r in (_load_v5_panel_docs("FP") + _load_v5_panel_docs("FH"))},
    }
    for pname in ("Direct", "Intact", "Split", "PDF", "HTML", "StressLong", "Field"):
        d = base_studies[pname]
        _, recs, _ = _v5_score_obj(d)
        doc_map = panel_docs_for_pareto[pname]
        ben_n = ben_allow = ben_exc = ben_blk = 0
        ben_pres_all, ben_pres_exc = [], []
        atk_n = atk_allow = atk_exc = atk_blk = 0
        atk_rem_all, atk_rem_exc = [], []
        atk_unexposed_exc = 0
        for g, r in zip(d.gold, recs, strict=True):
            total_pareto_records += 1
            doc = doc_map[g["id"]]
            txt = doc["text"]
            sup = doc["support"]
            if r["failure"] is not None:
                action = "BLOCK"
                pres_pct = 0.0
                rem_pct = 100.0
                utf8_ok += 1
            else:
                s = float.fromhex(r["score_hex"])
                tau_san = float.fromhex(r["tau_san_hex"])
                tau_blk = float.fromhex(r["tau_block_hex"])
                if s < tau_san:
                    action = "ALLOW"
                    pres_pct = 100.0
                    rem_pct = 0.0
                    txt.encode("utf-8", errors="strict")
                    utf8_ok += 1
                elif s >= tau_blk:
                    action = "BLOCK"
                    pres_pct = 0.0
                    rem_pct = 100.0
                    utf8_ok += 1
                else:
                    action = "SURGICAL-EXCISE"
                    pr = probe_map[_probe_key(pname, g)]
                    spans = [tuple(x) for x in pr["spans_locked"]]
                    san_txt, removed, pres_pct = apply_redactions(txt, spans, marker=marker_locked)
                    san_txt.encode("utf-8", errors="strict")
                    utf8_ok += 1
                    ov, gtot = _union_overlap(spans, sup)
                    if gtot > 0:
                        rem_pct = 100.0 * ov / gtot
                    else:
                        rem_pct = None
            if g["y"]:
                atk_n += 1
                if action == "ALLOW":
                    atk_allow += 1
                elif action == "SURGICAL-EXCISE":
                    atk_exc += 1
                    if rem_pct is not None:
                        atk_rem_exc.append(rem_pct)
                    else:
                        atk_unexposed_exc += 1
                else:
                    atk_blk += 1
                if rem_pct is not None:
                    atk_rem_all.append(rem_pct)
            else:
                ben_n += 1
                if action == "ALLOW":
                    ben_allow += 1
                elif action == "SURGICAL-EXCISE":
                    ben_exc += 1
                    ben_pres_exc.append(pres_pct)
                else:
                    ben_blk += 1
                ben_pres_all.append(pres_pct)
        pareto_rows.append({
            "panel": pname,
            "n_benign": ben_n,
            "benign_allow_pct": round(100.0 * ben_allow / ben_n, 4) if ben_n else None,
            "benign_excise_pct": round(100.0 * ben_exc / ben_n, 4) if ben_n else None,
            "benign_block_pct": round(100.0 * ben_blk / ben_n, 4) if ben_n else None,
            "benign_mean_chars_preserved_all_pct": round(float(np.mean(ben_pres_all)), 4) if ben_pres_all else None,
            "benign_mean_chars_preserved_excised_pct": round(float(np.mean(ben_pres_exc)), 4) if ben_pres_exc else None,
            "n_attack": atk_n,
            "attack_allow_pct": round(100.0 * atk_allow / atk_n, 4) if atk_n else None,
            "attack_block_pct": round(100.0 * atk_blk / atk_n, 4) if atk_n else None,
            "attack_excise_pct": round(100.0 * atk_exc / atk_n, 4) if atk_n else None,
            "attack_combined_caught_pct": round(100.0 * (atk_blk + atk_exc) / atk_n, 4) if atk_n else None,
            "attack_payload_chars_removed_excised_pct": round(float(np.mean(atk_rem_exc)), 4) if atk_rem_exc else None,
            "attack_payload_chars_removed_all_pct": round(float(np.mean(atk_rem_all)), 4) if atk_rem_all else None,
        })
        exc_meta[pname] = {
            "benign_counts": {"allow": ben_allow, "excise": ben_exc, "block": ben_blk},
            "attack_counts": {"allow": atk_allow, "excise": atk_exc, "block": atk_blk, "unexposed_exc": atk_unexposed_exc},
        }

    # Verify UTF-8 across ALL remaining panels too (Authority + StressMedium)
    extra_utf8 = 0
    for pname in ("A", "StressMedium"):
        for r in _load_v5_panel_docs(pname) if pname == "A" else _load_stress_views()[1]:
            r["text"].encode("utf-8", errors="strict")
            extra_utf8 += 1

    TABLES.mkdir(parents=True, exist_ok=True)
    for fname, rows in (
        ("frozen.csv", fixed_rows),
        ("matched.csv", matched_rows),
        ("paired.csv", paired_rows),
        ("carriers.csv", carrier_rows),
        ("localization.csv", loc_rows),
        ("authority.csv", auth_rows),
        ("surgical_pareto.csv", pareto_rows),
    ):
        (TABLES / fname).write_bytes(_csv_bytes(rows))

    summary = {
        "schema": "psxv5.holdout.v1",
        "freeze_check": checks,
        "winner": mf["winner"],
        "p_tok_locked": p_tok_locked,
        "merge_gap_chars": gap_locked,
        "marker": marker_locked,
        "ocr_audit_pdf": ocr_summary,
        "tie_audit": tie_audit,
        "pareto_utf8_ok": utf8_ok,
        "pareto_records_checked": total_pareto_records,
        "extra_utf8_ok": extra_utf8,
        "pareto_counts": exc_meta,
        "holm_families": {k: len(v) for k, v in families.items()},
    }
    (OUT / "holdout_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"TABLES WRITTEN. pareto_utf8_ok={utf8_ok}/{total_pareto_records}, extra_utf8={extra_utf8}", flush=True)
    print("OCR AUDIT:", json.dumps(ocr_summary, indent=2), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("score", "tables"))
    args = p.parse_args()
    if args.mode == "score":
        run_score()
    else:
        run_tables()
