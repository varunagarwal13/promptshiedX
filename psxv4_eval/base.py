"""Read-only dependency bindings and private/public paths for the one-shot evaluation."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

from psxv2.artifacts import ROOT, canonical, read, sha, sha_path
from psx3.transport import encode, rows, save_rows
from psx3.fetch import require

CODE = ROOT/"psxv4_eval"
DEV = ROOT/"results"/"v4_dev"
OUT = ROOT/"results"/"v4_holdout"
PRIVATE = OUT/"private"
REPORT = ROOT/"reports"/"v4"/"HOLDOUT_EVALUATION_REPORT.md"
FROZEN = "a4a8ad8857001aa39e51912640ced391bc0daf29"
ARCHIVE = "b1317185e0a2a25c1d047a473526b61923594bdd"
PARENT = ROOT/"results"/"v3"
ORDER = ("D","R","P","H","A","FP","FH","L")
MODE = "residual/conditional"
NORM = "teacher/dual"


def install(path, data):
    require(not path.is_symlink() and (path.resolve().is_relative_to(OUT) or path==REPORT),
            "Bad output path")
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        require(path.read_bytes()==data,"Replay mismatch "+path.name)
    else:
        with path.open("xb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
    return sha(data)


def put(name, obj):
    return install(OUT/name,encode(obj))


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def verify_base():
    require(Path(sys.executable).resolve()==(ROOT.parent/".psx2-env"/"Scripts"/"python.exe").resolve()
            and sys.version_info[:2]==(3,11) and Path.cwd().resolve()==ROOT and
            all(os.environ.get(k)==v for k,v in
                (("PYTHONPATH","."),("OMP_NUM_THREADS","1"),("OPENBLAS_NUM_THREADS","1"))),
            "Use the designated Python environment at repository root")
    require(git("branch","--show-current").strip()==b"feat/v4-upgrade","Wrong branch")
    git("merge-base","--is-ancestor",FROZEN,"HEAD")
    git("merge-base","--is-ancestor",ARCHIVE,FROZEN)
    paths = ("psxv4","results/v4_dev","psxv2","psx25","psx3","results/v3","results/v45_e2e","paper",
             "configs/v2","configs/v25","configs/v3","reports/v25","reports/v2")
    require(not git("diff","--name-only",FROZEN,"--",*paths),"Frozen project drift")
    catalog = DEV/"SHA256SUMS"
    require(catalog.read_bytes()==git("show",FROZEN+":results/v4_dev/SHA256SUMS"),"Replaced v4 catalog")
    files = {}
    for line in catalog.read_text("utf8").splitlines():
        digest,item = line.split("  ",1)
        require(item not in files and sha_path(ROOT/item)==digest,"Frozen dependency changed "+item)
        files[item] = digest
    require(len(files)==98 and read(DEV/"round3_gate.json")["decision"]=="FREEZE" and
            read(DEV/"round3_gate.json")["winner"]==MODE,"Not the approved candidate")
    return {"base":FROZEN,"previous":ARCHIVE,"catalog":sha_path(catalog),
            "frozen_files":len(files),"gate":files["results/v4_dev/round3_gate.json"]}


def code_hash(names):
    return {s:sha_path(CODE/s) for s in names}
