"""Count-only exclusion check on tokenizer-side evidence that never entered training."""
from __future__ import annotations

from collections import Counter
import gc

from psx25.base import get_rows
from psxv2.artifacts import ROOT, canonical, sha, sha_path
from psxv2.screen import parts, shingles, variants
from .admission import sealed_reference
from .coverage import write_record
from .normalizer import alias, lexicon

DEV = ROOT / "results" / "v4_dev"
ROLES = ("gradient", "fusion", "report", "threshold", "fresh")


def check(*, replay_quarantine=False):
    # Distinguish normalization evidence from new observations. Count any exact
    # or eight-word overlap against other roles, without revealing any match.
    from .evidence import fresh_texts, load
    from .contest import check_selection
    check_selection()
    vocab = lexicon(get_rows("gradient"))
    indices = {}
    hashes = {}
    counts = {}
    totals = {}
    for role in ROLES[1:]:
        rows = load(role)
        reads = {r["id"]:r["alt"]["sha256"] for r in rows if "alt" in r}
        texts = (fresh_texts()[1] if role=="fresh" else
                 {r["id"]:(r["g"],r["text"]) for r in get_rows(role)})
        old = set()
        for key,(group,text) in texts.items():
            alt, _ = alias(text,vocab)
            if alt is None:
                if key in reads:
                    raise ValueError("Unexpected alternate view")
                continue
            if key not in reads or sha(alt) != reads[key]:
                raise ValueError("Unbound alternate view")
            old.add(alt)
        forms = {v for t in old for v in variants(t)}
        grams = {w for v in forms for w in shingles(v,"eight")}
        indices[role] = (old,forms,grams)
        hashes[role] = sha(canonical(sorted(sha(t) for t in old)))
        totals[role] = {"rows":len(reads),"distinct":len(old),"distinct_8grams":len(grams)}
        del rows,texts
        gc.collect()
    def compare(source, texts):
        checks = {k:Counter(exact=0,normalized=0,eight=0) for k in indices if k!=source}
        for t in texts:
            forms = variants(t)
            grams = {w for v in forms for w in shingles(v,"eight")}
            for role,c in checks.items():
                raw, old, known = indices[role]
                c["exact"] += int(t in raw)
                c["normalized"] += int(not old.isdisjoint(forms))
                c["eight"] += int(not grams.isdisjoint(known))
        for role,c in checks.items():
            counts[role+"_vs_"+source] = dict(c)

    for role in ROLES[:-1]:
        rows = get_rows(role)
        raw = {t for row in rows for t in parts(row) if t.strip()}
        if role in indices:
            raw.update(indices[role][0])
        compare(role,raw)
        print("Checked evidence against",role,flush=True)
        del rows,raw
        gc.collect()
    extra = {text for _,text in fresh_texts()[1].values()}
    extra.update(indices["fresh"][0])
    compare("fresh",extra)
    ref,binding = sealed_reference()
    compare("sealed_stage",ref["texts"])
    clean = not any(any(v.values()) for v in counts.values())
    write_record("round3_alias_audit.json", {
        "code":sha_path(ROOT/"psxv4"/"normalizer.py"),"scope":"auxiliary input spellings only",
        "index_bindings":binding,"hashes":hashes,"sizes":totals,
        "comparisons":dict(counts),"disjoint":clean})
    if replay_quarantine:
        # The raw diagnostic above must reproduce byte for byte. Successful replay
        # additionally requires a fresh independent join of the retained readings.
        from .quarantine import run
        run()
    elif not clean:
        raise ValueError("Secondary projection collision")
