"""Score-blind exclusion for tokenizer readings. No classifier or prediction ledger access."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import gc

from psx25.base import get_rows
from psx3.disjoint import join
from psxv2.artifacts import ROOT, canonical, read, sha, sha_path
from psxv2.clusters import connected
from psxv2.ledger import commitments
from psxv2.screen import linked, variants, shingles

from .admission import sealed_reference
from .coverage import write_record
from .normalizer import alias, lexicon

DEV = ROOT/"results"/"v4_dev"


def closure(rows, excluded):
    """Real authenticated membership, including the benign host of each insertion."""
    graph = defaultdict(set)
    for r in rows:
        for _, k in linked(r):
            graph[k].add(r["root"])
    excluded = set(excluded)
    while True:
        n = len(excluded)
        for members in graph.values():
            if members & excluded:
                excluded.update(members)
        if len(excluded)==n:
            break
    return excluded


def confirm(retained, ref):
    # Independent literal shingle replay, without membership statistics for any one source.
    raw = {t for _,values,_,_ in retained for t in values}
    forms = {v for t in raw for v in variants(t)}
    eights = {w for v in forms for w in shingles(v, "eight")}
    counts = dict(exact=0, normalized=0, eight=0)
    for t in ref["texts"]:
        vv = variants(t)
        counts["exact"] += int(t in raw)
        counts["normalized"] += int(not forms.isdisjoint(vv))
        counts["eight"] += int(any(not eights.isdisjoint(shingles(v, "eight")) for v in vv))
    if any(counts.values()):
        raise ValueError("Residual authorization conflict")
    return counts


def run():
    prior = read(DEV/"round3_alias_audit.json")
    if (prior["code"] != sha_path(Path(__file__).with_name("normalizer.py")) or
            any(any(v.values()) for k,v in prior["comparisons"].items() if k!="report_vs_sealed_stage")):
        raise ValueError("Cross-role collision outside the permitted correction")
    vocab = lexicon(get_rows("gradient"))
    rows = get_rows("report")
    group = defaultdict(set)
    ancestors, native = defaultdict(set), defaultdict(set)
    for row in rows:
        root = row["root"]
        value, _ = alias(row["text"],vocab)
        if value:
            group[root].add(value)
        ancestors[root].update(t for _,t in linked(row))
        if "native" in row:
            native[root].add(row["native"]["sha256"])
    all_text = {t for values in group.values() for t in values}
    if sha(canonical(sorted(sha(t) for t in all_text))) != prior["hashes"]["report"]:
        raise ValueError("Tokenizer inventory changed")
    units = [(k,sorted(v),sorted(ancestors[k]),sorted(native[k])) for k,v in sorted(group.items())]
    ref,binding = sealed_reference()
    if binding!=prior["index_bindings"]:
        raise ValueError("Staging reference changed")
    # The source identities come from the original development commitments.
    from psxv2.protocol import sources
    families = {k:p["dataset"] for k,p in sources().items() if p["split"]=="val_select"}
    _, conflicts, proof = join(units,families,dev=ref)
    exclude = closure(rows,conflicts)
    retained = [item for item in units if item[0] not in exclude]
    clean = confirm(retained,ref)
    del ref
    gc.collect()
    links = connected(rows)
    linked_components = {links[x] for x in exclude}
    secondary = {r for r,c in links.items() if c in linked_components}
    accepted = sorted(r["id"] for r in rows if r["root"] not in exclude)
    removed = sorted(r["id"] for r in rows if r["root"] in exclude)
    if not accepted or len(accepted)+len(removed)!=len(rows):
        raise ValueError("Admission denominator changed")
    info = {"role":"val_select","fold_sha256":commitments()["val_select"],
            "protocol":sha_path(Path(__file__).with_name("EXCLUSION.md")),
            "code":sha_path(Path(__file__)),"opening_audit":sha_path(DEV/"round3_alias_audit.json"),
            "staging":binding,"projection_proof":proof,
            "independent_retained_intersections":clean,
            "retained_other_intersections":{k:v for k,v in prior["comparisons"].items()
                                            if k!="report_vs_sealed_stage"},
            "removed_roots":sorted(exclude), "excluded_count":len(removed),
            "excluded_sha256":sha(canonical(removed)), "accepted_count":len(accepted),
            "accepted_sha256":sha(canonical(accepted)),
            "retained_alias_roots":len(retained),
            "retained_alias_root_sha256":sha(canonical([v[0] for v in retained])),
            "sensitivity_component_exclusions":sorted(secondary)}
    write_record("round3_quarantine.json",info)
    print("Quarantined",len(conflicts),"roots before closure,",len(exclude),"after,",len(removed),
          "rows. Remaining",len(accepted),"rows. Component sensitivity",len(secondary),
          "roots. Retained intersections",clean,flush=True)
