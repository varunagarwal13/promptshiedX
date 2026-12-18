"""Seal the study or reproduce its derived artifacts from immutable local evidence."""
import argparse
import gzip
import json
from pathlib import PurePosixPath, Path
import tempfile

from psxv2.artifacts import ROOT, atomic, canonical, sha_path, sha, read
from psx25.base import save, signed
from psxv2.gateway import chain_tip

from .audit import scope
from .common import OUT, WORK
from .report import publish
from .stats import run

INDEX=OUT/"SHA256SUMS"
RECEIPT=OUT/"checksum_receipt.json"
REPORT=ROOT/"E2E_ADAPTIVE_SYSTEMS_REPORT.md"
ARTIFACTS=("metrics_summary.json","gpu_telemetry.csv","plots/pareto.svg","plots/robustness.svg",
           "plots/concurrency.svg")


def digest(path):
    if path==REPORT:
        return sha(path.read_bytes().replace(b"\r\n",b"\n"))
    return sha_path(path)


def archived_tip():
    tip="0"*64
    with gzip.open(OUT/"gateway_decisions.jsonl.gz","rt",encoding="utf8") as rows:
        for line in rows:
            item=json.loads(line)
            observed=item.pop("digest")
            if item["previous"]!=tip or sha(canonical(item))!=observed:
                raise ValueError("Archived native gateway chain mismatch")
            tip=observed
    return tip


def index():
    files=[REPORT]
    for folder in (ROOT/"psx4", ROOT/"tests/v4",OUT):
        files.extend(p for p in folder.rglob("*") if p.is_file() and not p.is_symlink()
                     and "__pycache__" not in p.parts and p not in (INDEX,RECEIPT))
    return {p.relative_to(ROOT).as_posix():digest(p) for p in sorted(files)}


def seal():
    if INDEX.exists() or RECEIPT.exists():
        raise FileExistsError("Phase 4 evidence is already sealed")
    scope()
    files=index()
    atomic(INDEX,"".join(f"{value}  {path}\n" for path,value in files.items()).encode())
    observation=read(OUT/"metrics_summary.json")
    result={"files":len(files),"catalog_sha256":sha_path(INDEX),
            "overlap_sha256":sha_path(OUT/"overlap.json"),
            "model_receipt_sha256":sha_path(OUT/"model_receipt.json"),
            "evaluations":observation["e2e"]["observations"],
            "concurrency_cells":len(observation["latency"]),
            "gateway_audit_tip":archived_tip(),"phase5":False}
    save(RECEIPT,result)
    return verify()


def verify():
    scope()
    result=signed(RECEIPT)
    pairs=[line.split("  ",1) for line in INDEX.read_text("utf8").splitlines()]
    expected={k:v for v,k in pairs}
    for k in expected:
        path=PurePosixPath(k)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("Unsafe checksum path")
    if (result["catalog_sha256"]!=sha_path(INDEX) or result["files"]!=len(expected)
        or len(expected)!=len(pairs) or expected!=index()
        or result["overlap_sha256"]!=sha_path(OUT/"overlap.json")
        or result["model_receipt_sha256"]!=sha_path(OUT/"model_receipt.json")):
        raise ValueError("Evidence digest mismatch")
    if (WORK/"gateway_audit.jsonl").is_file():
        if chain_tip(WORK/"gateway_audit.jsonl")!=result["gateway_audit_tip"]:
            raise ValueError("Gateway chain mismatch")
    if archived_tip()!=result["gateway_audit_tip"]:
        raise ValueError("Public native gateway evidence mismatch")
    for manifest,receipt in (("tasks.json","overlap.json"),
                             ("supplement_tasks.json","supplement_overlap.json")):
        proof=signed(OUT/receipt)
        if (proof["tasks_sha256"]!=sha_path(OUT/manifest) or proof["development"]!=84154
                or any(proof["overlap"]["intersections_after_filter"].values())):
            raise ValueError("Invalid development-disjoint admission "+manifest)
    print("Verified",result["files"],"files",result["catalog_sha256"],flush=True)
    return result


def replay():
    verify()
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="psx4-replay-",dir=WORK) as temp:
        folder=Path(temp)
        report=folder/REPORT.name
        publish(run(folder),folder,report)
        for path in ARTIFACTS:
            if sha_path(folder/path)!=sha_path(OUT/path):
                raise ValueError("Replay mismatch "+path)
        if sha_path(report)!=digest(REPORT):
            raise ValueError("Report replay mismatch")
    print("Reproduced metrics, telemetry, all three SVG plots, and report. Model calls: 0.")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    group=cli.add_mutually_exclusive_group()
    group.add_argument("--create",action="store_true")
    group.add_argument("--verify-only",action="store_true")
    args=cli.parse_args()
    if args.create:
        seal()
    elif args.verify_only:
        verify()
    else:
        replay()
