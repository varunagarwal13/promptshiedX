from dataclasses import replace
from types import SimpleNamespace

import pytest

from psx25.fusion import PARAMS, recipe
from psx25.offline import OfflineFirewall
from psxv2.ir import text_document
from psxv2.native import POLICY, TASK
from psxv2.risk import RootScore, fit
from psxv2.scoring import Engine


class LocalEncoder:
    sep, mask, blind = 3, 4, False

    @property
    def backend(self):
        return self

    def encode(self, text, add_special_tokens=False):
        return SimpleNamespace(ids=list(text.encode("ascii")),
                               offsets=[(i, i+1) for i in range(len(text))])

    def task_prefix(self, doc):
        return (1, 2)


def offline(mode):
    firewall = OfflineFirewall.__new__(OfflineFirewall)
    firewall.mode = mode
    firewall.spec = recipe()
    firewall.maps = {mode: {"indirect": {"names": list(PARAMS[mode]), "intercept": .6,
                                        "weights": dict.fromkeys(PARAMS[mode], 1.)}}}
    firewall.cutoffs = {"R": fit([RootScore(str(i), "R", "calib", 0, (2.,)) for i in range(12000)],
                                  "R", "m", "f")}
    enc = LocalEncoder()
    firewall.modern = Engine(enc, lambda batch: [.3 for _ in batch], capacity=0)
    if mode == "fused":
        stub = SimpleNamespace(backend_tokenizer=enc, cls_token_id=2, sep_token_id=3)
        firewall.specialist = Engine(enc, lambda batch: [4. for _ in batch], reference=stub,
                                     capacity=0)
    else:
        firewall.specialist = None
    return firewall


def test_offline_alert_abstention_and_separate_models():
    with pytest.raises(PermissionError):
        OfflineFirewall("heldout")
    raw = text_document("The first clause. The second phrase in the document.", "R", (23,))
    doc = replace(raw, task=TASK, policy_hash=POLICY)
    solo, fused = offline("solo"), offline("fused")
    x, y = solo.assess(doc), fused.assess(doc)
    assert x.local_digest == y.local_digest and x.reason is y.reason is None
    assert x.consumer_digest == y.consumer_digest == doc.digest
    assert "p_native" not in x.terms_hex and "p_native" in y.terms_hex
    assert set(x.decisions.values()) == {"BELOW_THRESHOLD"}
    assert set(y.decisions.values()) == {"REVIEW"}
    assert len(solo.modern.batches.cache) == len(fused.specialist.batches.cache) == 0
    assert x == solo.assess(doc)
    for wrong in (raw, replace(doc, views={"signed_delegation": True}),
                  replace(doc, failures=("uncertain",))):
        result = solo.assess(wrong)
        assert result.reason and result.margin_hex == "inf"
        assert set(result.decisions.values()) == {"REVIEW"}
