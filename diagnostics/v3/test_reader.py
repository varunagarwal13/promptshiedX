import numpy as np
import pymupdf as fitz
import pytest
from crop import read_pdf, retry

from psxv2.ir import scoped_edit, text_document


def image_pdf():
    with fitz.open() as d:
        page = d.new_page(width=144, height=144)
        page.draw_rect(fitz.Rect(24, 24, 60, 40), fill=(0, 0, 0))
        img = page.get_pixmap().tobytes("png")
    with fitz.open() as d:
        page = d.new_page(width=144, height=144)
        page.insert_image(page.rect, stream=img)
        return d.tobytes()


def result(conf=0.97):
    return [[[[32, 32], [52, 32], [52, 48], [32, 48]], "Cobalt", conf]], None


def test_crop_inverse():
    pixels = np.full((150, 150, 3), 255, np.uint8)
    assert retry(pixels, lambda x: pytest.fail()) is None
    pixels[40:50, 60:90, :] = 0
    assert retry(pixels, lambda x: result())[0][0] == [
        [60, 40],
        [70, 40],
        [70, 48],
        [60, 48],
    ]
    assert retry(pixels, lambda x: result(0.4)) is None
    assert retry(pixels, lambda x: result(float("nan"))) is None
    assert retry(np.zeros_like(pixels), lambda x: pytest.fail()) is None


def test_failed_read_stays_closed():
    a, b, log = read_pdf(image_pdf(), lambda x: (None, None))
    assert a is b and b.failures == ("empty_scan",) and log[0]["lines"] == 0


def test_clean_path_and_uncertain():
    for conf in (0.97, 0.2):
        a, b, log = read_pdf(image_pdf(), lambda x: result(conf))
        assert a is b and not log
        assert bool(b.failures) == (conf < 0.5)


def test_retry_is_never_editable():
    calls = iter([(None, None), result()])
    before, after, log = read_pdf(image_pdf(), lambda x: next(calls))
    assert before.failures and not after.failures and after.text == "Cobalt"
    assert log == [dict(page=1, lines=1)]
    assert after.original == before.original and not after.atoms[0].reversible


def test_exact_edit():
    keep = "Café label β.\n"
    drop = "Résumé card is red."
    doc = text_document(keep + drop, "R")
    updated, info = scoped_edit(doc, {doc.atoms[-1].aid}, (keep.strip(),))
    assert info["ranges"] == [[len(keep.encode()), len(doc.text.encode())]]
    assert updated.text.encode() == keep.encode() + b"\n[removed]\n"
    with pytest.raises(ValueError):
        scoped_edit(doc, {doc.atoms[0].aid}, (keep.strip(),))


def test_quota():
    with fitz.open() as d:
        for _ in range(21):
            d.new_page()
        with pytest.raises(ValueError, match="Unsupported"):
            read_pdf(d.tobytes())
