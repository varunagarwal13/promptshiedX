"""Extract plot coordinates from the immutable margins and launch the vector-only renderer."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from psxv2.artifacts import ROOT
from .metrics import Ordered
from .fetch import OUT
from .panels import load, MAIN
from .transport import save_rows


def build(folder=OUT):
    data = {}
    for name in MAIN[:5]:
        panel = load(name)
        data[name] = {}
        for key, score in panel.main().items():
            pts = Ordered(panel.y, score).point(curves=True)
            data[name][key] = {k: v.tolist() for k, v in pts["curve"].items()}
    save_rows(folder/"figure_data.jsonl.gz", [data])
    python = os.getenv("PSX_REPORT_PYTHON")
    if not python and os.name == "nt" and (tool := shutil.which("pdftoppm")):
        loc = Path(tool).parents[4]/"python"/"python.exe"
        if loc.is_file():
            python = str(loc)
    subprocess.run([python or sys.executable, "-B", "-m", "psx3.vector", str(folder)], cwd=ROOT,
                   check=True, env={**os.environ, "PYTHONUTF8": "1", "PYTHONHASHSEED": "0"})
