"""Screen new consumer texts and separately identify overlap in tokenizer-side spellings."""
from __future__ import annotations

from collections import Counter,defaultdict
import gc

from psx25.base import get_rows, signed
from psx3.seal import AUDIT, inputs
from psx3.disjoint import join
from psx3.stage import STAGES
from psxv2.screen import shingles,variants
from psxv4.normalizer import alias
from psxv4.detector import SpellingInventory
from psxv4.evidence import fresh_texts

from .admission import extended_dev
from .base import DEV,OUT,code_hash,put,read,require,rows,sha,sha_path,verify_base,canonical
from .projections import OCR,LONG,STRESS,RETRY


def new_entries():
    units = defaultdict(list)
    for meta,entry in zip(rows(OUT/STRESS),rows(LONG),strict=True):
        require(meta["id"]==entry["id"],"Unpaired stress record")
        for layout,doc in entry["docs"].items():
            require(sha(doc["text"])==meta["consumer"][layout],"Unscreened text")
            units["L-"+meta["unit"]].append(doc["text"])
    for meta,entry in zip(rows(OUT/RETRY),rows(OCR),strict=True):
        require(meta["id"]==entry["id"],"Unpaired OCR record")
        if entry["doc"] is not None:
            require(sha(entry["doc"]["text"])==meta["body"],"Changed retry text")
            units["O-"+meta["unit"]].append(entry["doc"]["text"])
    for unit,values in sorted(units.items()):
        yield unit,values,[unit[2:]],[sha(v) for v in values]


def projection_index(vocab):
    excluded = set(read(DEV/"round3_quarantine.json")["removed_roots"])
    variants_dev = set()
    for role in ("fusion","threshold","report"):
        for row in get_rows(role):
            if role=="report" and row["root"] in excluded:
                continue
            value,_ = alias(row["text"],vocab)
            if value:
                variants_dev.add(value)
    for _,text in fresh_texts()[1].values():
        value,_ = alias(text,vocab)
        if value:
            variants_dev.add(value)
    return variants_dev


def spelling_diagnostic(rejected):
    # Model-side projections never change the populations or input bytes.
    vocab = SpellingInventory()
    spellings = defaultdict(set)
    digests = {}
    recovered = {r["id"]:r["doc"] for r in rows(OCR)}
    names = {r["id"]:r["unit"] for r in rows(OUT/STRESS)}
    for p in (*STAGES,"L"):
        actual = LONG if p=="L" else inputs(p)
        for r in rows(actual):
            if p=="L" and "L-"+names[r["id"]] in rejected:
                continue
            for name in (("medium","long") if p=="L" else ("intact",) if p=="R" else ("native",)):
                doc = recovered.get(r["id"],r["docs"][name])
                if doc is None:
                    continue
                a,_ = alias(doc["text"],vocab)
                if a:
                    ident = p+"/"+r["id"]+"/"+name
                    spellings[a].add(ident)
                    digests[ident] = sha(a)
    lookup = defaultdict(set)
    gram = defaultdict(set)
    for t,keys in spellings.items():
        for v in variants(t):
            lookup[v].update(keys)
            for s in shingles(v,"eight"):
                gram[s].update(keys)
    print("Alternative internal spelling projections",len(digests),flush=True)
    def compare(pool):
        conflict = {k:set() for k in ("exact","normalized","eight")}
        for item in pool:
            if item in spellings:
                conflict["exact"].update(spellings[item])
            for v in variants(item):
                if v in lookup:
                    conflict["normalized"].update(lookup[v])
                for s in shingles(v,"eight"):
                    if s in gram:
                        conflict["eight"].update(gram[s])
        return {k:sorted(v) for k,v in conflict.items()}
    old = projection_index(vocab)
    model = compare(old)
    raw = compare(extended_dev()["texts"])
    return {"internal_inputs":len(digests),"commitment":sha(canonical(digests)),
            "supplemental_and_signed_views":raw,"retained_development_aliases":model,
            "retained_development_alias_count":len(old),"filtered_by_model_spelling":0}


def run():
    verify_base()
    p = read(OUT/"projections.json")
    for asset,filename in (("stress",LONG),("stress_manifest",OUT/STRESS),
                           ("retry",OCR),("retry_manifest",OUT/RETRY)):
        require(p[asset]["sha256"]==sha_path(filename),"Projection dependency changed")
    new = list(new_entries())
    require(sum(k.startswith("L-") for k,*_ in new)==320,"Wrong number of pairs")
    # Use the registered check orientation for both document variants together.
    accepted, conflicts, proof = join(new,signed(AUDIT)["heldout_sources"],dev=extended_dev())
    require(not any(k.startswith("O-") for k in conflicts),"Conflict on a recovered primary carrier")
    rejected = {k:sorted(v) for k,v in sorted(conflicts.items())}
    gc.collect()
    alt = spelling_diagnostic(rejected)
    info = {"audit":proof,"rejected":rejected,
            "retained_pairs":sum(k.startswith("L-") for k in accepted),
            "model_side_only":alt,
            "dependencies":{k:sha_path(OUT/k) for k in ("development.json","projections.json")},
            "code":code_hash(("derived.py","admission.py","projections.py"))}
    print("Derived proof",put("derived.json",info),"retained pairs",info["retained_pairs"],
          "alternate-only hits",
          {k:{a:len(z) for a,z in alt[k].items()} for k in
           ("supplemental_and_signed_views","retained_development_aliases")},flush=True)


if __name__=="__main__":
    run()
