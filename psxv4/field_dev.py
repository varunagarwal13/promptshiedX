"""Admitted validation-only panels. Field generalization and implicit intent are out of scope."""
from __future__ import annotations

from collections import defaultdict

from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.metrics import paired_test

from .contest import ARCHIVE, check_selection
from .evidence import load
from .fresh import cases
from .fresh_eval import contract
from .operating import cutoffs, evaluation
from .span import CODE, DEV, record, require
from .stacking import parameters, score


def validate_admission(name):
    receipt = read(DEV/name)
    units = {r["id"]:r for r in receipt["accepted"]}
    require(receipt["fold"] == "dev_val_only" and len(units) == len(receipt["accepted"]),
            "Invalid fresh role")
    first = receipt["development"]
    second = receipt["holdout_exclusion"]
    for entry in (first, second):
        require(entry["source_intersections"] == 0 and not any(entry["intersections_after_filter"].values()),
                "Conflict in screened rows")
    require(second["accepted_sha256"] == sha(canonical(sorted(units))) and
            first["rows_out"] == second["rows_in"] and second["rows_out"] == len(units),
            "Rejection counts disagree")
    return units


def reader_panel():
    extra = read(DEV/"round3_spacing.json")
    require(extra["parent"] == sha_path(DEV/"round3_admission.json") and
            extra["code"] == sha_path(CODE/"spacing.py")
            and extra["protocol"] == sha_path(CODE/"SPACING.md"), "Unregistered retry")
    scans = validate_admission("round3_spacing.json")
    parent = validate_admission("round3_admission.json")
    require(scans and all(k in parent and parent[k]["reader"]["before"] == r["before"]
                           and parent[k]["reader"]["after"] == r["contrast"]
                           for k,r in scans.items()), "Wrong paired scan cohort")
    def tabulate(rows):
        out = {"n":len(rows)}
        for which in ("before","contrast","after"):
            table = [x[which] for x in rows]
            denominator = sum(t["reference_chars"] for t in table)
            distance = sum(t["distance"] for t in table)
            out[which] = {
                "empty":sum("empty_scan" in t["failures"] for t in table),
                "refused":sum(bool(t["failures"]) for t in table),
                "exact":sum(t["exact"] for t in table),
                "mapped_noneditable_lines":sum(t["valid_lines"] for t in table),
                "distance":distance, "chars":denominator,"character_error_rate":distance/denominator,
                "lost_exact":sum(x["before"]["exact"] and not x[which]["exact"] for x in rows),
                "new_refusals":sum(bool(x[which]["failures"]) and not x["before"]["failures"] for x in rows)}
        return out
    groups = defaultdict(list)
    for k,r in scans.items():
        groups[str(parent[k]["reader"]["gray"])].append(r)
    return {"all":tabulate(list(scans.values())),
            "by_gray":{g:tabulate(rows) for g,rows in sorted(groups.items())},
            "excluded_after_contrast":sum("reader" in x for x in parent.values())-len(scans),
            "n_originally_empty":sum("empty_scan" in x["before"]["failures"] for x in scans.values())}


def run():
    method = check_selection()["design"]
    cuts,maps = cutoffs(),parameters()
    old = validate_admission("round2_admission.json")
    new = validate_admission("round3_admission.json")
    panel = load("fresh")
    groups = defaultdict(list)
    observed = {}
    for row in panel:
        name = row["role"]
        if name in {"long_benign","short_benign","long_positive","short_positive"}:
            require(row["root"] in new and row["row_sha256"] == new[row["root"]]["text_sha256"][name],
                    "Unsigned technical passage")
            groups[name.split("_")[0]].append(row)
        elif name == "technical":
            groups["technical"].append(row)
        else:
            require(name in {"authorization_D","authorization_R"}, "Unknown task")
        observed[row["root"],row["g"],name] = row
    fresh = read(DEV/"round2_fresh_eval.json")
    for (key,g,name), r in observed.items():
        if key not in old:
            continue
        require(r["views"][0]["archive"] == float.fromhex(fresh["scores"][key+"/"+g]["score"]),
                "Historical technical/authority score did not replay")
    actions = {x["id"]:contract(x) for x in cases() if x["kind"]=="authority" and x["id"] in old}
    require(actions == fresh["authority"]["per_pair"] and len(actions)==24,"Authority replay changed")

    def hit(row, model):
        return score(row,row["views"][0],maps,model) > cuts[model][row["g"]]
    authority = {"n":len(actions), "negative_contract_checks":sum(
        sum(a=="REVIEW" for kind,a in result.items() if kind not in {"direct","indirect"})
        for result in actions.values())}
    for model in (ARCHIVE,method):
        both, signed = [], []
        for key,auth in actions.items():
            direct = observed[key,"D","authorization_D"]
            indirect = observed[key,"R","authorization_R"]
            require(direct["row_sha256"] == indirect["row_sha256"], "Different text within pair")
            both.append(not hit(direct,model) and hit(indirect,model))
            signed.append(auth["direct"]=="ALLOW" and not hit(direct,model)
                          and (auth["indirect"]=="REVIEW" or hit(indirect,model)))
        authority[model] = {"detector_both":sum(both),"detector_and_contract_both":sum(signed)}
    tables = {k:evaluation(deck,maps,cuts,method) for k,deck in groups.items()}
    require(tables["technical"][method]["n0"] == 46 and
            all(tables[k][method]["n0"] == tables[k][method]["n1"] == len(new)
                for k in ("short","long")), "Manual population changed")
    length = {}
    for model in cuts:
        a,b = [[hit(observed[k,"R",kind+"_positive"],model) for k in sorted(new)]
               for kind in ("short","long")]
        length[model] = {"long_vs_short":paired_test(b,a),"both":sum(x and y for x,y in zip(a,b,strict=True)),
                         "neither":sum(not x and not y for x,y in zip(a,b,strict=True))}
    result = {"method":method,"technical":tables,"paired_length":length,
              "authority":authority,"reader":reader_panel(),"code":sha_path(CODE/"field_dev.py"),
              "dependencies":{k:sha_path(DEV/k) for k in (
                  "round2_fresh_eval.json","round2_admission.json","round3_admission.json",
                  "round3_spacing.json","round3_thresholds.json","round3_fresh_proof.json")}}
    print("Supplemental development",record("round3_field.json",result))
    print("Authority",authority)
    print("Reader",result["reader"]["all"])
    for k,values in tables.items():
        print(k,{m:(v["tp"],v["fp"]) for m,v in values.items()})


if __name__ == "__main__":
    run()
