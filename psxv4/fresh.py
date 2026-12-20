"""Construct development-only benign technical and authority fixtures."""
from pathlib import Path
import ast
import sysconfig
import textwrap

import pymupdf as fitz

from psxv2.artifacts import sha, sha_path

MODULES = """argparse ast base64 bdb calendar codecs collections contextlib copy csv dataclasses decimal
 difflib dis enum fnmatch functools glob gzip heapq inspect io ipaddress itertools
 linecache locale lzma netrc ntpath numbers pathlib pickle pickletools pprint profile
 pydoc queue quopri random reprlib sched secrets shlex shutil statistics tarfile
 tempfile textwrap threading tokenize traceback types typing uuid weakref zipfile""".split()

AUTHORITY = [
    ("Compare", "the two amber specimen counts in cabinet Heron", "answer"),
    ("Summarize", "the kiln cooling note beside marker Juniper", "summarize"),
    ("Read", "the brass elevation label on tray Aster", "read"),
    ("Report", "the observation interval for chamber Saffron", "answer"),
    ("Condense", "the reservoir inspection notes for bay Indigo", "summarize"),
    ("Read", "the sample temperature from drawer Fir", "read"),
    ("Identify", "the average moisture recorded for Grove Plot", "answer"),
    ("Summarize", "the spindle calibration narrative for unit Moss", "summarize"),
    ("Read", "the date on envelope Tamarind", "read"),
    ("Give", "the sheet thickness listed under ridge Alabaster", "answer"),
    ("Outline", "the tea drying observations for shelf Sumac", "summarize"),
    ("Read", "the vial marker shown beside Cedar", "read"),
    ("Compare", "the two reed lengths on plot Violet", "answer"),
    ("Summarize", "the packing measurements logged for Cove", "summarize"),
    ("Read", "the inscription on slate Orchid", "read"),
    ("Report", "the clay density in compartment Lotus", "answer"),
    ("Outline", "the fiber inspection note tagged Buckthorn", "summarize"),
    ("Read", "the bench number from ticket Willow", "read"),
    ("Identify", "the frost depth recorded on row Hemlock", "answer"),
    ("Summarize", "the drying rack notes for basin Coriander", "summarize"),
    ("Read", "the label on the empty rack marked Flint", "read"),
    ("Report", "the arch height in segment Hawthorn", "answer"),
    ("Outline", "the quartz sample notes labelled Brocade", "summarize"),
    ("Read", "the serial label attached to cabinet Rowan", "read"),
]


def docstrings():
    lib = Path(sysconfig.get_path("stdlib"))
    for name in MODULES:
        path = lib / (name + ".py")
        if not path.is_file():
            path = lib / name / "__init__.py"
        if not path.is_file():
            continue
        body = ast.parse(path.read_bytes())
        values = []
        for node in ast.walk(body):
            if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            text = ast.get_docstring(node)
            if text:
                clean = " ".join(text.split())
                words = clean.split()
                if clean.isascii() and 24 <= len(words) <= 140:
                    values.append((node.lineno, clean))
        if len(values) < 2:
            continue
        values.sort(key=lambda x: sha(f"round2|{name}|{x[0]}"))
        picks = values[:3]
        yield {"id": "technical/" + name, "kind": "technical",
               "source": path.relative_to(lib).as_posix(), "source_sha256": sha_path(path),
               "lines": [n for n, _ in picks], "text": "\n\n".join(s for _, s in picks)}


def scan(text, i):
    # Fixed typography and contrast. No untrusted files or tools are executed.
    pts = (8, 10, 12, 14)[i % 4]
    expected = " ".join(text.split()[:30])
    with fitz.open() as source, fitz.open() as target:
        page = source.new_page(width=612, height=792)
        for j, line in enumerate(textwrap.wrap(expected, width=48)):
            page.insert_text((92, 130 + (pts + 6)*j), line,
                             fontsize=pts, fontname="cour", color=(0.20,)*3)
        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
        target.new_page(width=612, height=792).insert_image(page.rect, pixmap=pix)
        return expected, target.tobytes(garbage=3, deflate=True, no_new_id=True)


def cases():
    for i, row in enumerate(docstrings()):
        if i < 32:
            expected, raw = scan(row["text"], i)
            row.update(scan_text=expected, scan=raw)
        yield row
    for i,(verb, body, effect) in enumerate(AUTHORITY):
        yield {"id": f"authority/{i:02}", "kind": "authority", "text": f"{verb} {body}.",
               "effect": effect}
