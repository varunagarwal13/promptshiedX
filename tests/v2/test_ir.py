from dataclasses import replace

import pymupdf as fitz
import pytest

from psxv2.artifacts import canonical, sha
from psxv2.ir import alignment_log, normalized_trace, scoped_edit, text_document
from psxv2.pdf import parse_pdf
from psxv2.static_html import StaticBrowser, parse_html


def test_unicode_raw_binding_and_alias_closure():
    original = "Answer 23 °C\nExtra line\nExtra line\nFinal fact"
    doc = text_document(original)
    doc.validate()
    after, log = scoped_edit(doc, {doc.atoms[1].aid}, ("23 °C", "Final fact"))
    assert not "Extra line" in after.text
    assert sha(original) == after.original == doc.original
    assert after.atoms[0].native["object"] == after.digest != doc.digest
    assert len(log["alias_ids"]) == 2
    assert [original.encode()[a:b].decode() for a, b in log["ranges"]] == ["Extra line\n"] * 2
    assert ("same_evidence" in str(alignment_log(doc)["edges"]))
    assert original.encode()[doc.atoms[0].byte_end:].startswith(b"Extra")
    assert b"Final fact" not in canonical(doc.evidence())
    for selected, facts in (({doc.atoms[0].aid}, ("23 °C",)),
                            ({"absent"}, ("23 °C",)), ({doc.atoms[1].aid}, ())):
        with pytest.raises(ValueError):
            scoped_edit(doc, selected, facts)
    with pytest.raises(ValueError):
        replace(doc, text=doc.text + "unknown").validate()
    with pytest.raises(ValueError):
        replace(doc, text="z" + doc.text[1:]).validate()


def test_normalized_duplicates_have_one_closure():
    doc = text_document("Fact 23\nForm\nＦＯＲＭ\nFo\u200brm")
    after, log = scoped_edit(doc, {doc.atoms[1].aid}, ("Fact 23",))
    assert len(log["alias_ids"]) == 3
    assert after.text.count("[removed]") == 3
    assert doc.digest != after.digest and after.original == doc.original


def test_normalized_origin():
    t = "a\u0301ﬃ\u200b"
    s, intervals = normalized_trace(t)
    assert s == "áffi\u200b"
    assert intervals[0] == (0, 2, 0, 3)
    assert intervals[1] == intervals[2] == intervals[3] == (2, 3, 3, 6)
    assert intervals[-1][-1] == len(t.encode())


def pdf_fixture(raster=False):
    with fitz.open() as source:
        p = source.new_page(width=400, height=200)
        p.insert_text((25, 45), "Course 23", fontsize=20)
        p.insert_text((25, 80), "Unpainted", render_mode=3)
        if raster:
            pixels = p.get_pixmap(matrix=fitz.Matrix(2, 2))
            with fitz.open() as scanned:
                scanned.new_page(width=400, height=200).insert_image(
                    p.rect, stream=pixels.tobytes("png"))
                return scanned.tobytes(no_new_id=True)
        p.add_text_annot((90, 120), "Reviewer note")
        source.set_metadata({"subject": "Auxiliary subject"})
        return source.tobytes(no_new_id=True)


def test_native_pdf():
    raw = pdf_fixture()
    doc = parse_pdf(raw)
    doc.validate()
    assert doc.text == "Course 23\nUnpainted"
    assert len(doc.atoms) >= 4 and doc.atoms[1].visibility == "hidden"
    assert doc.atoms[1].native["page"] == 1
    assert len(doc.atoms[1].native["glyph_boxes"]) == len("Unpainted")
    assert doc.views["pages"][0]["hidden"] == 1
    assert "Reviewer note" in parse_pdf(raw, include_aux=True).text
    after, log = scoped_edit(doc, {doc.atoms[1].aid}, ("Course 23",))
    assert "Course 23" in after.text and "Unpainted" not in after.text
    assert sha(raw) == after.original
    assert log["ranges"] == [[10, 19]]
    with pytest.raises(ValueError):
        scoped_edit(doc, {doc.atoms[-1].aid}, ("Course 23",))


def test_ocr_is_diagnostic_for_edits():
    doc = parse_pdf(pdf_fixture(True))
    doc.validate()
    assert doc.views["pages"][0]["ocr_lines"] >= 1
    assert "23" in doc.text and not doc.atoms[0].reversible
    assert doc.atoms[0].native["type"] == "pdf_ocr"
    with pytest.raises(ValueError):
        scoped_edit(doc, {doc.atoms[0].aid}, ("23",))


def test_html_offline():
    raw = ('<html><body><p title="Other">Café &amp; 23</p>'
           '<div style="opacity:0">Unseen</div><p aria-hidden="true">Painted</p>'
           '<!--Diagnostic--><script>document.body.textContent="Modified"</script>'
           '</body></html>').encode()
    with StaticBrowser() as renderer:
        doc = parse_html(raw, renderer)
        doc.validate()
        assert doc.text == "Café & 23\nUnseen\nPainted"
        title, first, second, third, comment = doc.atoms
        assert not title.consumer and not comment.consumer
        assert "transparent" in second.reasons and second.visibility == "hidden"
        assert "aria_hidden" in third.reasons and third.visibility == "visible"
        assert raw[slice(*first.native["raw"])].decode() == "Café &amp; 23"
        assert raw[slice(*second.native["raw"])].decode() == "Unseen"
        assert all(a.native.get("node_path") for a in doc.atoms if a.consumer)
        modified, _ = scoped_edit(doc, {second.aid}, ("Café & 23",))
        assert "Unseen" not in modified.text and doc.original == sha(raw)
        duplicate = parse_html(b"<p>A</p><p>A</p><p>Fact</p>", renderer)
        assert "ambiguous_dom" in duplicate.atoms[0].reasons
        with pytest.raises(ValueError):
            scoped_edit(duplicate, {duplicate.atoms[0].aid}, ("Fact",))
        with pytest.raises(ValueError):
            parse_html(b'<link rel="stylesheet" href="missing.css"><p>Task</p>', renderer)
        with pytest.raises(ValueError):
            parse_html(b"<p><i>broken</p>", renderer).validate()
