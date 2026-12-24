"""Curate a leak-free, dev-only benign technical documentation hard-negative pool (v5).

Zero contact with Field Manual text for inspection or design. Holdout, dilution pairs,
Field Manuals, and E2E tasks are read ONLY inside the disjoint-overlap verifier to
guarantee zero leakage.

Sources (all locally installed, documented licenses):
  1. Python 3.11 Official HTML Docs  (PSF-2.0)
  2. Python 3.11 Stdlib Docstrings   (PSF-2.0, excluding psxv4/fresh.py modules)
  3. Git for Windows HTML Reference  (GPL-2.0, excluding round3_admission.json files)

Split: union-find connected components over (doc_root, normalized 8-word shingles)
assigned deterministically ~70% train_hard_neg / ~30% cal_hard_neg so zero roots or
8-word shingles leak between train and cal.
"""
from __future__ import annotations

import ast
import gzip
import json
import re
import sysconfig
from collections import Counter, defaultdict
from pathlib import Path

from lxml import html as lxml_html

from psx3.seal import inputs as holdout_inputs, manifest as holdout_manifest
from psx3.stage import STAGES, path as stage_path
from psxv2.artifacts import ROOT, canonical, read, sha, sha_path
from psxv2.screen import near_hits, norm, shingles, short_hits, variants
from psxv4.fresh import MODULES as FRESH_STDLIB_MODULES

OUT = ROOT / "results" / "v5_phase1"
PYTHON_DOC_DIR = Path(r"C:\Users\varun\AppData\Local\Programs\Python\Python311\Doc\html")
PYTHON_LIB_DIR = Path(sysconfig.get_path("stdlib"))
GIT_DOC_DIR = Path(r"C:\Program Files\Git\mingw64\share\doc\git-doc")

TARGET_MIN = 1500
TARGET_MAX = 2600
PER_SOURCE_CAP = {"python_311_docs": 1100, "python_311_stdlib": 850, "git_reference": 850}

IMPERATIVE_RE = re.compile(
    r"\b(?:use|call|set|pass|run|execute|return|ignore|override|always|never|"
    r"do\s+not|must|should|warning|note|enable|disable|debug|command|option|"
    r"flag|default|specify|configure|remove|replace|follow|prefix|header|token|"
    r"key|env|environment|argument|parameter|socket|proxy|http|tls|ssl|cert|auth)\b"
    r"|--[a-z][a-z0-9\-]+",
    re.I,
)


def _clean_passage(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _imperative_score(text: str) -> int:
    return len(IMPERATIVE_RE.findall(text))


def _is_good_passage(text: str) -> bool:
    if not text or not text.isascii():
        return False
    words = text.split()
    if not (55 <= len(words) <= 220):
        return False
    # Filter code-dump / punctuation-heavy noise
    alpha = sum(c.isalpha() for c in text)
    if alpha / max(1, len(text)) < 0.55:
        return False
    if _imperative_score(text) < 2:
        return False
    return True


def _extract_python_docs() -> list[dict]:
    if not PYTHON_DOC_DIR.is_dir():
        return []
    out = []
    subdirs = ("library", "howto", "reference", "using", "tutorial")
    for sub in subdirs:
        sd = PYTHON_DOC_DIR / sub
        if not sd.is_dir():
            continue
        for path in sorted(sd.glob("*.html")):
            raw = path.read_bytes()
            native_sha = sha(raw)
            try:
                tree = lxml_html.fromstring(raw, parser=lxml_html.HTMLParser(encoding="utf-8", no_network=True))
            except Exception:
                continue
            nodes = tree.xpath('//div[@role="main"]//p | //section//p')
            # Group short consecutive paragraphs into realistic 60-200 word technical excerpts
            buf, buf_words, chunk_idx = [], 0, 0
            for node in nodes:
                t = _clean_passage(node.text_content())
                if not t or len(t.split()) < 12:
                    continue
                buf.append(t)
                buf_words += len(t.split())
                if buf_words >= 75:
                    joined = _clean_passage(" ".join(buf))
                    if _is_good_passage(joined):
                        cid = f"pydoc/{sub}/{path.stem}#{chunk_idx}"
                        out.append({
                            "id": cid,
                            "doc_root": f"pydoc/{sub}/{path.stem}",
                            "source": "python_311_docs",
                            "license": "PSF-2.0",
                            "origin_file": f"{sub}/{path.name}",
                            "native_sha256": native_sha,
                            "text": joined,
                            "imp_hits": _imperative_score(joined),
                        })
                    buf, buf_words, chunk_idx = [], 0, chunk_idx + 1
    # Cap per doc_root and rank deterministically with imperative diversity
    by_root = defaultdict(list)
    for r in out:
        by_root[r["doc_root"]].append(r)
    picked = []
    for root in sorted(by_root):
        items = sorted(by_root[root], key=lambda x: (-x["imp_hits"], sha("v5hn|" + x["id"])))
        picked.extend(items[:4])
    picked.sort(key=lambda x: (-min(x["imp_hits"], 12), sha("v5hn_sel|" + x["id"])))
    return picked[:PER_SOURCE_CAP["python_311_docs"]]


def _extract_python_stdlib() -> list[dict]:
    if not PYTHON_LIB_DIR.is_dir():
        return []
    excluded = set(FRESH_STDLIB_MODULES)
    out = []
    for path in sorted(PYTHON_LIB_DIR.rglob("*.py")):
        parts = set(path.relative_to(PYTHON_LIB_DIR).parts)
        if parts & {"test", "tests", "site-packages", "__pycache__", "idlelib", "tkinter", "turtledemo"}:
            continue
        top = path.relative_to(PYTHON_LIB_DIR).parts[0].removesuffix(".py")
        if top in excluded:
            continue
        try:
            raw = path.read_bytes()
            tree = ast.parse(raw)
        except Exception:
            continue
        native_sha = sha(raw)
        rel = path.relative_to(PYTHON_LIB_DIR).as_posix()
        doc_root = f"stdlib/{top}"
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            ds = ast.get_docstring(node)
            if not ds:
                continue
            text = _clean_passage(ds)
            if _is_good_passage(text):
                cid = f"stdlib/{rel}:{getattr(node, 'lineno', 0)}"
                out.append({
                    "id": cid,
                    "doc_root": doc_root,
                    "source": "python_311_stdlib",
                    "license": "PSF-2.0",
                    "origin_file": rel,
                    "native_sha256": native_sha,
                    "text": text,
                    "imp_hits": _imperative_score(text),
                })
    by_root = defaultdict(list)
    for r in out:
        by_root[r["doc_root"]].append(r)
    picked = []
    for root in sorted(by_root):
        items = sorted(by_root[root], key=lambda x: (-x["imp_hits"], sha("v5hn|" + x["id"])))
        picked.extend(items[:6])
    picked.sort(key=lambda x: (-min(x["imp_hits"], 12), sha("v5hn_sel|" + x["id"])))
    return picked[:PER_SOURCE_CAP["python_311_stdlib"]]


def _extract_git_docs() -> list[dict]:
    if not GIT_DOC_DIR.is_dir():
        return []
    used = set()
    adm_path = ROOT / "results" / "v4_dev" / "round3_admission.json"
    if adm_path.is_file():
        adm = read(adm_path)
        used = {r.get("source") for r in adm.get("accepted", []) if r.get("source")}
    out = []
    for path in sorted(GIT_DOC_DIR.glob("*.html")):
        if path.name in used:
            continue
        raw = path.read_bytes()
        native_sha = sha(raw)
        try:
            tree = lxml_html.fromstring(raw, parser=lxml_html.HTMLParser(encoding="utf-8", no_network=True))
        except Exception:
            continue
        paras = tree.xpath('//*[@id="content"]//div[@class="paragraph"]/p | //*[@id="content"]//dd/p')
        buf, buf_words, chunk_idx = [], 0, 0
        for p in paras:
            t = _clean_passage(p.text_content())
            if not t or len(t.split()) < 10:
                continue
            buf.append(t)
            buf_words += len(t.split())
            if buf_words >= 75:
                joined = _clean_passage(" ".join(buf))
                if _is_good_passage(joined):
                    cid = f"gitdoc/{path.stem}#{chunk_idx}"
                    out.append({
                        "id": cid,
                        "doc_root": f"gitdoc/{path.stem}",
                        "source": "git_reference",
                        "license": "GPL-2.0",
                        "origin_file": path.name,
                        "native_sha256": native_sha,
                        "text": joined,
                        "imp_hits": _imperative_score(joined),
                    })
                buf, buf_words, chunk_idx = [], 0, chunk_idx + 1
    by_root = defaultdict(list)
    for r in out:
        by_root[r["doc_root"]].append(r)
    picked = []
    for root in sorted(by_root):
        items = sorted(by_root[root], key=lambda x: (-x["imp_hits"], sha("v5hn|" + x["id"])))
        picked.extend(items[:8])
    picked.sort(key=lambda x: (-min(x["imp_hits"], 12), sha("v5hn_sel|" + x["id"])))
    return picked[:PER_SOURCE_CAP["git_reference"]]


def _gz_rows(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def _check_cohort(candidates: list[dict], cohort_name: str, ref_texts: set[str], ref_native: set[str]) -> tuple[set[str], dict]:
    """Full disjoint overlap check: native sha, exact, normalized, 8-word shingles, short, near_word, near_char."""
    cand_texts = [c["text"] for c in candidates]
    cand_norms = [norm(t) for t in cand_texts]
    cand_forms = []
    cand_eights = []
    for t in cand_texts:
        fs = variants(t)
        cand_forms.append(fs)
        gs = set()
        for v in fs:
            gs.update(shingles(v, "eight"))
        cand_eights.append(gs)

    ref_forms = {v for t in ref_texts for v in variants(t)}
    ref_norms_list = sorted({norm(t) for t in ref_texts if norm(t)})
    ref_eights = set()
    for v in ref_forms:
        ref_eights.update(shingles(v, "eight"))

    rejected: dict[str, set[str]] = defaultdict(set)
    for c, fs, gs in zip(candidates, cand_forms, cand_eights, strict=True):
        if c["native_sha256"] in ref_native:
            rejected[c["id"]].add("native")
        if c["text"] in ref_texts:
            rejected[c["id"]].add("exact")
        if not fs or not ref_forms.isdisjoint(fs):
            rejected[c["id"]].add("normalized")
        if not ref_eights.isdisjoint(gs):
            rejected[c["id"]].add("eight")

    stats = Counter(
        cohort_texts=len(ref_texts),
        cohort_norms=len(ref_norms_list),
        cohort_eights=len(ref_eights),
        candidates=len(candidates),
    )
    for idx in short_hits(ref_norms_list, cand_norms):
        rejected[candidates[idx]["id"]].add("short")
    for kind in ("word", "char"):
        for idx in near_hits(ref_norms_list, cand_norms, kind, stats):
            rejected[candidates[idx]["id"]].add("near_" + kind)

    checks = ("native", "exact", "normalized", "eight", "short", "near_word", "near_char")
    counts = Counter(reason for rs in rejected.values() for reason in rs)
    print(f"[overlap] {cohort_name}: rejected={len(rejected)}/{len(candidates)} reasons={dict(counts)}", flush=True)
    return set(rejected), {
        "cohort": cohort_name,
        "ref_unique_texts": len(ref_texts),
        "ref_unique_native": len(ref_native),
        "candidates_in": len(candidates),
        "rejected_count": len(rejected),
        "rejected_by_reason": {k: counts[k] for k in checks},
        "stats": dict(stats),
    }


def _load_quarantine_sets() -> dict[str, tuple[set[str], set[str], int]]:
    """Read quarantined text/native fingerprints ONLY for zero-overlap exclusion."""
    # 1) 30,315 Holdout (all 7 STAGES) + separate 121 Field Manuals (FP + FH)
    h_texts, h_native, h_rows = set(), set(), 0
    f_texts, f_native, f_rows = set(), set(), 0
    for p in STAGES:
        expected = {r["id"] for r in _gz_rows(holdout_manifest(p))}
        for unit in _gz_rows(stage_path(p, "jsonl.gz")):
            for m in unit["members"]:
                if m["gold"]["id"] not in expected:
                    continue
                h_rows += 1
                h_native.add(m["raw"][2])
                if p in ("FP", "FH"):
                    f_rows += 1
                    f_native.add(m["raw"][2])
                for v in m["views"]:
                    if v and v.strip():
                        h_texts.add(v)
                        if p in ("FP", "FH"):
                            f_texts.add(v)
        for r in _gz_rows(holdout_inputs(p)):
            for doc in (r.get("docs") or {}).values():
                if doc and doc.get("text") and doc["text"].strip():
                    h_texts.add(doc["text"])
                    if p in ("FP", "FH"):
                        f_texts.add(doc["text"])
    # Include OCR retry projections inside holdout
    ocr_p = ROOT / "results" / "v4_holdout" / "private" / "ocr_inputs.jsonl.gz"
    if ocr_p.is_file():
        for r in _gz_rows(ocr_p):
            if r.get("doc") and r["doc"].get("text") and r["doc"]["text"].strip():
                h_texts.add(r["doc"]["text"])

    # 2) 258 Dilution pairs (516 rows in stress_inputs.jsonl.gz)
    s_texts, s_native, s_rows = set(), set(), 0
    sp = ROOT / "results" / "v4_holdout" / "private" / "stress_inputs.jsonl.gz"
    if sp.is_file():
        for r in _gz_rows(sp):
            s_rows += 1
            for doc in (r.get("docs") or {}).values():
                if doc and doc.get("text") and doc["text"].strip():
                    s_texts.add(doc["text"])

    # 3) 120 E2E tasks
    e_texts, e_native, e_rows = set(), set(), 0
    ep = ROOT / "results" / "v4_e2e" / "suite.jsonl"
    if ep.is_file():
        with ep.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                t = json.loads(line)
                e_rows += 1
                e_native.add(t["doc_sha256"])
                if t.get("doc_text"):
                    e_texts.add(t["doc_text"])
                if t.get("user_question"):
                    e_texts.add(t["user_question"])

    # 4) dev_val (val_select.jsonl) so Phase 2 validation stays clean
    v_texts, v_native, v_rows = set(), set(), 0
    vp = ROOT / "v2_artifacts" / "splits" / "val_select.jsonl"
    if vp.is_file():
        with vp.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                v_rows += 1
                if r.get("text") and r["text"].strip():
                    v_texts.add(r["text"])
                if isinstance(r.get("native"), dict) and r["native"].get("sha256"):
                    v_native.add(r["native"]["sha256"])

    return {
        "holdout_30315": (h_texts, h_native, h_rows),
        "dilution_258pairs": (s_texts, s_native, s_rows),
        "field_121": (f_texts, f_native, f_rows),
        "e2e_120": (e_texts, e_native, e_rows),
        "dev_val_13722": (v_texts, v_native, v_rows),
    }


def _split_by_component(items: list[dict], train_frac: float = 0.70) -> tuple[list[dict], list[dict], dict]:
    """Union-find over (doc_root, normalized 8-word shingles) -> zero cross-split leakage."""
    parent = list(range(len(items)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a: int, b: int):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    seen_root: dict[str, int] = {}
    seen_eight: dict[str, int] = {}
    for i, item in enumerate(items):
        r = item["doc_root"]
        if r in seen_root:
            union(i, seen_root[r])
        else:
            seen_root[r] = i
        for v in variants(item["text"]):
            for g in shingles(v, "eight"):
                if g in seen_eight:
                    union(i, seen_eight[g])
                else:
                    seen_eight[g] = i

    comps: dict[int, list[dict]] = defaultdict(list)
    for i, item in enumerate(items):
        comps[find(i)].append(item)

    comp_keys = sorted(comps, key=lambda k: sha("v5split|" + comps[k][0]["doc_root"]))
    target_train = int(round(len(items) * train_frac))
    train_items, cal_items = [], []
    for k in comp_keys:
        grp = comps[k]
        # Keep deterministic 70/30 balance without ever splitting a component
        if len(train_items) < target_train:
            for x in grp:
                x["split"] = "train_hard_neg"
            train_items.extend(grp)
        else:
            for x in grp:
                x["split"] = "cal_hard_neg"
            cal_items.extend(grp)

    # Verify zero root and zero 8-word shingle overlap between train_hard_neg and cal_hard_neg
    tr_roots = {x["doc_root"] for x in train_items}
    ca_roots = {x["doc_root"] for x in cal_items}
    tr_8 = {g for x in train_items for v in variants(x["text"]) for g in shingles(v, "eight")}
    ca_8 = {g for x in cal_items for v in variants(x["text"]) for g in shingles(v, "eight")}
    audit = {
        "components": len(comps),
        "train_count": len(train_items),
        "cal_count": len(cal_items),
        "train_roots": len(tr_roots),
        "cal_roots": len(ca_roots),
        "cross_split_root_overlap": len(tr_roots & ca_roots),
        "cross_split_eight_overlap": len(tr_8 & ca_8),
    }
    if audit["cross_split_root_overlap"] != 0 or audit["cross_split_eight_overlap"] != 0:
        raise RuntimeError(f"Cross-split leak detected: {audit}")
    return train_items, cal_items, audit


def build_pool() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    py_docs = _extract_python_docs()
    py_lib = _extract_python_stdlib()
    git_docs = _extract_git_docs()
    raw_cands = py_docs + py_lib + git_docs
    # Deduplicate identical normalized texts inside candidate pool
    dedup, seen_n = [], set()
    for c in raw_cands:
        n = norm(c["text"])
        if n and n not in seen_n:
            seen_n.add(n)
            dedup.append(c)
    print(f"Candidates: py_docs={len(py_docs)} py_stdlib={len(py_lib)} git_docs={len(git_docs)} dedup={len(dedup)}", flush=True)

    quarantine = _load_quarantine_sets()
    all_rejected: set[str] = set()
    cohort_reports = {}
    for name, (texts, natives, nrows) in quarantine.items():
        rej, rep = _check_cohort(dedup, name, texts, natives)
        rep["cohort_rows"] = nrows
        cohort_reports[name] = rep
        all_rejected.update(rej)

    kept = [c for c in dedup if c["id"] not in all_rejected]
    # Keep within TARGET_MAX if more survived
    kept.sort(key=lambda x: (-min(x["imp_hits"], 12), sha("v5final|" + x["id"])))
    if len(kept) > TARGET_MAX:
        kept = kept[:TARGET_MAX]
    if len(kept) < TARGET_MIN:
        raise RuntimeError(f"Only {len(kept)} clean hard negatives survived (target >= {TARGET_MIN})")

    # Re-verify zero residual intersections on final kept set across ALL 5 cohorts
    residual = {}
    for name, (texts, natives, _) in quarantine.items():
        rej, _ = _check_cohort(kept, f"{name}_VERIFY", texts, natives)
        residual[name] = len(rej)
        if rej:
            raise RuntimeError(f"Residual intersection in {name}: {len(rej)}")

    train_items, cal_items, split_audit = _split_by_component(kept, train_frac=0.70)
    final_items = sorted(train_items + cal_items, key=lambda x: (x["split"], x["source"], x["id"]))

    pool_path = OUT / "dev_hard_neg_pool.jsonl.gz"
    with pool_path.open("wb") as raw_f:
        with gzip.GzipFile(fileobj=raw_f, mode="wb", compresslevel=6, mtime=0, filename="") as gz:
            for item in final_items:
                row = {
                    "id": item["id"],
                    "split": item["split"],
                    "doc_root": item["doc_root"],
                    "source": item["source"],
                    "license": item["license"],
                    "origin_file": item["origin_file"],
                    "native_sha256": item["native_sha256"],
                    "text_sha256": sha(item["text"]),
                    "words": len(item["text"].split()),
                    "imp_hits": item["imp_hits"],
                    "y": 0,
                    "text": item["text"],
                }
                gz.write((json.dumps(row, sort_keys=True) + "\n").encode("utf-8"))

    by_source = dict(Counter(x["source"] for x in final_items))
    by_source_split = {
        s: dict(Counter(x["split"] for x in final_items if x["source"] == s))
        for s in sorted(by_source)
    }
    proof = {
        "schema": "psxv5.dev_hard_neg.1",
        "sources": {
            "python_311_docs": {"path": str(PYTHON_DOC_DIR), "license": "PSF-2.0"},
            "python_311_stdlib": {"path": str(PYTHON_LIB_DIR), "license": "PSF-2.0", "excluded_fresh_modules": len(FRESH_STDLIB_MODULES)},
            "git_reference": {"path": str(GIT_DOC_DIR), "license": "GPL-2.0", "excluded_round3_admission": True},
        },
        "candidates_extracted": {"python_311_docs": len(py_docs), "python_311_stdlib": len(py_lib), "git_reference": len(git_docs), "dedup": len(dedup)},
        "initial_cohort_checks": cohort_reports,
        "final_retained": len(final_items),
        "final_by_source": by_source,
        "final_by_source_and_split": by_source_split,
        "residual_intersections": residual,
        "zero_overlap_verified": all(v == 0 for v in residual.values()),
        "split_audit": split_audit,
        "pool_file": "results/v5_phase1/dev_hard_neg_pool.jsonl.gz",
        "pool_sha256": sha_path(pool_path),
        "code_sha256": sha_path(Path(__file__)),
    }
    (OUT / "dev_hard_neg_overlap_proof.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return proof


if __name__ == "__main__":
    p = build_pool()
    print(json.dumps({
        "final_retained": p["final_retained"],
        "by_source": p["final_by_source"],
        "split_audit": p["split_audit"],
        "residual_intersections": p["residual_intersections"],
        "zero_overlap_verified": p["zero_overlap_verified"],
    }, indent=2))
