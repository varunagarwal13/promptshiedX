"""Typeset the architecture and reframe the frozen vector panels at print size."""

import re
from pathlib import Path

import pymupdf as pdf

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
INK = (0.06, 0.16, 0.26)
TEAL = (0, 0.38, 0.36)
WHITE = (1, 1, 1)


def new_page(width, height):
    doc = pdf.open()
    page = doc.new_page(width=width, height=height)
    for face in ("helv", "hebo"):
        page.insert_font(fontname="Embedded" + face, fontbuffer=pdf.Font(face).buffer)
    return doc, page


def label(page, x, y, text, size=9, bold=False, color=INK, align="center"):
    font = "hebo" if bold else "helv"
    width = pdf.get_text_length(text, fontname=font, fontsize=size)
    x -= width * {"right": 1, "center": 0.5, "left": 0}[align]
    page.insert_text(
        (x, y), text, fontsize=size, fontname="Embedded" + font, color=color
    )


def export(doc, name):
    doc.subset_fonts()
    doc.save(HERE / (name + ".pdf"), garbage=4, deflate=True, no_new_id=True)


def architecture():
    doc, page = new_page(512, 153)
    stages = [
        ("Signed origin", "Direct request", "Ordered RAG", "PDF or static HTML"),
        (
            "Canonical record",
            "Consumer text",
            "Source coordinates",
            "Reader disagreements",
        ),
        (
            "Routed scoring",
            "Direct or indirect head",
            "Local and joint views",
            "Solo or Fused map",
        ),
        (
            "Policy decision",
            "Channel cutoff",
            "Admission and veto",
            "Scoped edit checks",
        ),
    ]
    for i, (title, *lines) in enumerate(stages):
        x = 132 * i + 1
        color = TEAL if i == 2 else INK
        page.draw_rect(
            (x, 1, x + 114, 81), color=color, fill=(0.96, 0.98, 0.99), width=0.8
        )
        page.draw_rect((x, 1, x + 114, 23), color=color, fill=color)
        label(page, x + 57, 16, title, 10, True, WHITE)
        for j, line in enumerate(lines):
            label(page, x + 57, 38 + j * 16, line, 9.1)
        if i < 3:
            page.draw_line((x + 114, 42), (x + 127, 42), color=TEAL, width=1.6)
            page.draw_polyline(
                [(x + 125, 39), (x + 130, 42), (x + 125, 45)], color=TEAL, fill=TEAL
            )
    page.draw_rect((1, 95, 379, 119), color=TEAL, fill=(0.91, 0.97, 0.96))
    label(
        page,
        190,
        110,
        "Offline calibration    /    Benign root maxima by channel and format",
        9.3,
        True,
        TEAL,
    )
    page.draw_polyline(
        [(379, 107), (454, 107), (454, 85)], color=TEAL, width=1.3, closePath=False
    )
    page.draw_polyline([(451, 89), (454, 84), (457, 89)], color=TEAL, fill=TEAL)
    page.draw_rect((1, 129, 511, 152), color=INK, fill=INK)
    label(
        page,
        256,
        144,
        "Decision log    /    ALLOW     REWRITE     REVIEW     BLOCK      /      Digests, evidence spans and reasons",
        9,
        True,
        WHITE,
    )
    export(doc, "architecture")


def ranking():
    source = pdf.open(RESULTS / "v3/plots/figures.pdf")
    sheet = source[0]
    # Keep the original vector paths. Reset text in embedded fonts.
    words = [
        span
        for block in sheet.get_text("dict")["blocks"]
        for line in block["lines"]
        for span in line["spans"]
    ]
    sheet.clean_contents()
    stream = sheet.get_contents()[0]
    source.update_stream(
        stream, re.sub(rb"(?s)\bBT\b.*?\bET\b", b"", source.xref_stream(stream))
    )
    sheet = source.reload_page(sheet)
    assert not sheet.get_text().strip()
    source.xref_set_key(sheet.xref, "Resources", "<<>>")
    doc, page = new_page(690, 349)
    for j, x in enumerate([405, 778]):
        box = pdf.Rect(x, 95, x + 332, 417)
        left = 356 * j
        page.show_pdf_page(pdf.Rect(left, 0, left + 332, 322), source, 0, clip=box)
        for span in words:
            sx, sy = span["origin"]
            if (sx, sy) in box and span["text"] not in ("B", "C"):
                label(
                    page,
                    left + sx - x,
                    sy - 95,
                    span["text"],
                    max(11.5, span["size"]),
                    "Bold" in span["font"],
                    align="left",
                )
    for left, top, width in [
        (1, 477, 142),
        (143, 501, 171),
        (314, 525, 147),
        (461, 597, 108),
        (569, 621, 120),
    ]:
        page.show_pdf_page(
            pdf.Rect(left, 323, left + width, 347),
            source,
            0,
            clip=pdf.Rect(801, top, 801 + width, top + 24),
        )
        span = next(
            s for s in words if s["origin"][0] > 850 and top < s["origin"][1] < top + 24
        )
        label(
            page, left + 47, 340, span["text"], 12, "Bold" in span["font"], align="left"
        )
    export(doc, "rag_roc")


def concurrency():
    raw = (RESULTS / "v4/plots/concurrency.svg").read_text()
    raw = raw.replace('font-size="13"', 'font-size="16"')
    raw = raw.replace('font-size="18"', 'font-size="20"')
    raw = re.sub(r'<text [^>]*y="(?:44|72)".*?</text>', "", raw)
    drawing = pdf.open("svg", raw.encode())
    doc = pdf.open("pdf", drawing.convert_to_pdf())
    doc[0].set_cropbox(pdf.Rect(16, 85, 984, 680))
    export(doc, "concurrency")


if __name__ == "__main__":
    architecture()
    ranking()
    concurrency()
