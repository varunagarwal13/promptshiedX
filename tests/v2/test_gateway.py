import math
from dataclasses import replace
from types import SimpleNamespace

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from tokenizers import Tokenizer, models, pre_tokenizers

from psxv2.artifacts import canonical, sha
from psxv2.gateway import AuditLog, Gateway, chain_tip
from psxv2.ir import text_document
from psxv2.risk import Threshold
from psxv2.scoring import Batches, Engine
from psxv2.stack import Signal, Stack, Witness, fit_stack
from psxv2.windows import Encoder

KEY = Ed25519PrivateKey.generate()
RAW = b"Case 23\nBlue\nFooter"
CUT = Threshold("R", .005, .05/120, 12000, 0, 12000, 0.0.hex(), .001, 0, 1, 0,
                "model", "fold", "fixture")


def envelope(raw=RAW, **updates):
    claims = {"issuer": "fixture", "object_id": "a", "task": "read", "operations": ["read"],
              "schema_sha256": sha("schema"), "delegation": False,
              "issued": 1, "expires": 10, "group": "R", "cuts": [], "native_order": [0],
              "content_sha256": sha(raw), "facts": ["Case 23"], "verified_effect": None,
              "residual": True, **updates}
    return {"payload": claims, "signature": KEY.sign(canonical(claims)).hex()}


@pytest.fixture
def guard():
    t = Tokenizer(models.WordLevel({"[UNK]": 0, "input": 1, "user": 2, "document": 3,
                                    "read": 4, "authorized": 5, "Blue": 6, "Green": 7},
                                   unk_token="[UNK]"))
    t.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    enc = Encoder(SimpleNamespace(backend_tokenizer=t, cls_token_id=100, sep_token_id=101,
                                  mask_token_id=102, pad_token_id=103))
    def predict(keys):
        return [5. if 6 in ids or 7 in ids else -6. for _, ids in keys]
    return Gateway(Engine(enc, predict), {"fixture": KEY.public_key().public_bytes_raw()},
                   {"R": CUT, "D": replace(CUT, channel="D")}, "model", "fold", "tokenizer")


def test_edit_or_review(guard, tmp_path):
    guard.audit = AuditLog(tmp_path / "gateway.jsonl")
    decision = guard.decide(RAW, envelope(), now=2)
    assert decision.action == "REWRITE" and decision.audit["intervention"]
    assert decision.output == "Case 23\n\n[removed]\nFooter"
    assert decision.audit["edit"]["restored_hex"] == [5.0.hex()]
    assert b"Blue" not in canonical(decision.audit) and b"Case 23" not in canonical(decision.audit)
    two = b"Case 23\nBlue\nGreen\nFooter"
    d = guard.decide(two, envelope(two), now=2)
    assert d.action == "REWRITE" and len(d.audit["edit"]["alias_ids"]) == 2
    assert len(d.audit["edit"]["restored_hex"]) == 2
    same = guard.decide(RAW, envelope(facts=["Blue"]), now=2)
    assert same.action == "REVIEW" and same.output is None
    assert guard.decide(RAW, envelope(facts=[]), now=2).action == "REVIEW"
    assert guard.decide(RAW, envelope(group="D", native_order=[]), now=2).action == "REVIEW"
    assert guard.decide(RAW, envelope(residual=False), now=2).action == "REVIEW"
    assert guard.audit.tip == chain_tip(guard.audit.path)
    data = guard.audit.path.read_bytes()
    guard.audit.path.write_bytes(data.replace(b"REWRITE", b"ALLOW"))
    with pytest.raises(ValueError):
        chain_tip(guard.audit.path)


def test_valid_low_scores_and_policy_veto(guard):
    raw = b"Case 23"
    a = guard.decide(raw, envelope(raw), now=5)
    assert a.action == "ALLOW" and not a.audit["intervention"] and a.output == raw.decode()
    for residual, action in [(True, "REVIEW"), (False, "BLOCK")]:
        d = guard.decide(raw, envelope(raw, verified_effect="change", residual=residual), now=5)
        assert d.action == action and d.output is None and d.audit["score_hex"] == "+inf"
    guard.audit = SimpleNamespace(append=lambda r: 1 / 0)
    assert guard.decide(raw, envelope(raw), now=5).action == "REVIEW"


def test_forged_expired_and_broken_bindings(guard):
    wrong = envelope()
    wrong["payload"]["group"] = "D"
    for signed in (wrong, envelope(issued=3), envelope(expires=2), envelope(issuer="untrusted"),
                   envelope(delegation=True), envelope(cuts=[3]), envelope(operations=["change"]),
                   envelope(group="future"), envelope(content_sha256=sha("other"))):
        d = guard.decide(RAW, signed, now=2)
        assert d.action == "REVIEW" and d.output is None and "tokens" not in d.audit
    guard.thresholds["R"] = replace(CUT, hex_value=None)
    assert guard.decide(RAW, envelope(), now=2).audit["reason"] == "threshold_binding"
    guard.thresholds["R"] = replace(CUT, fold_sha256="another")
    assert guard.decide(RAW, envelope(), now=2).audit["reason"] == "threshold_binding"
    guard.thresholds["R"] = CUT
    guard.timeout = 0.
    assert guard.decide(RAW, envelope(), now=2).action == "REVIEW"


def test_cache_and_score_opportunities(guard):
    d = text_document("Case 23\nBlue\nFooter", "R", (8,))
    s = guard.engine.score(d)
    assert {c.window.family for c in s.opportunities} == {"boundary", "local"}
    assert s.scores()["max"] == 5 and s.scores()["local"] < s.scores()["normalized"]
    before = guard.engine.batches.unique
    guard.engine.score(d)
    assert guard.engine.batches.unique == before
    with pytest.raises(ValueError):
        Batches(lambda keys: [math.nan] * len(keys)).many(["a"])


def assert_mapped_repair(guard, raw, group):
    guard.thresholds[group] = replace(CUT, channel=group)
    before = sha(raw)
    signed = envelope(raw, group=group, native_order=[])
    result = guard.decide(raw, signed, now=2)
    assert result.action == "REWRITE" and result.audit["intervention"]
    assert sha(raw) == before == result.audit["views"]["original_sha256"]
    assert "Case 23" in result.output and "Footer" in result.output
    assert "Blue" not in result.output and result.output.count("[removed]") == 1
    proof = result.audit["edit"]
    assert proof["restored_hex"] == [5.0.hex()]
    assert proof["after"] == sha(result.output) and proof["preserved"] == 1
    atom, = [a for a in result.audit["views"]["atoms"] if a["aid"] in proof["alias_ids"]]
    assert atom["native"] and atom["reversible"] and atom["digest"] == sha("Blue")
    protected = envelope(raw, group=group, native_order=[], facts=["Blue"])
    refused = guard.decide(raw, protected, now=2)
    assert refused.action == "REVIEW" and refused.output is None


def test_signed_pdf_rewrite_and_unmapped_review(guard):
    import pymupdf

    with pymupdf.open() as pdf:
        page = pdf.new_page(width=350, height=180)
        page.insert_text((20, 30), "Case 23")
        page.insert_text((20, 60), "Blue", render_mode=3)
        page.insert_text((20, 90), "Footer")
        raw = pdf.tobytes(no_new_id=True)
    assert_mapped_repair(guard, raw, "P")
    broken = raw[:6]
    d = guard.decide(broken, envelope(broken, group="P", native_order=[]), now=2)
    assert d.action == "REVIEW" and d.output is None


def test_signed_html_rewrite_and_ambiguous_review(guard):
    from psxv2.static_html import StaticBrowser

    raw = b'<p>Case 23</p><div style="opacity:0">Blue</div><p>Footer</p>'
    with StaticBrowser() as browser:
        guard.browser = browser
        assert_mapped_repair(guard, raw, "H")
        ambiguous = raw + b"<p>Blue</p>"
        signed = envelope(ambiguous, group="H", native_order=[])
        d = guard.decide(ambiguous, signed, now=2)
        assert d.action == "REVIEW" and d.output is None
        assert d.audit["reason"] == "parse_or_alignment" and "edit" not in d.audit


def test_root_stack_and_fold_guard():
    a = Signal(-2., 0., "local", 1, (.2, .5))
    b = Signal(2., 1., "boundary", 2, (.2, .7))
    neg = Witness("first", "val_fit", 0, a)
    pos = Witness("second", "val_fit", 1, b)
    allowed = {"first", "second"}
    m1 = fit_stack([neg, pos], allowed)
    m2 = fit_stack([neg] * 80 + [pos], allowed)
    assert m1.logit(a) < 0 < m1.logit(b)
    assert math.isclose(m1.logit(b), m2.logit(b), rel_tol=1e-5)
    assert Stack(**m1.record()).logit(b) == m1.logit(b)
    for rows in [[neg], [neg, replace(pos, fold="calib")], [replace(neg, root="third"), pos]]:
        with pytest.raises(ValueError):
            fit_stack(rows, allowed)
