import pytest
import torch
import torch.nn.functional as F

from psx25.base import config, get_rows
from psx25.sampling import View, batch_order, isolated
from psx25.train import lr_at, objective
from psxv2.schedule import Example


def test_loss_matches_ce_and_resists_high_margin_negatives():
    cfg = config()["fit"]
    z = torch.tensor([[1., 3.], [0., 5.], [3., 1.], [5., 0.]], requires_grad=True)
    plain = objective(z, {**cfg, "negative_focal": 0, "pairwise": 0})
    expected = F.cross_entropy(z, torch.tensor([1, 0, 1, 0]), label_smoothing=.04)
    assert torch.allclose(plain, expected)
    loss = objective(z, cfg)
    loss.backward()
    assert z.grad[1, 1] > z.grad[3, 1] and z.grad[1, 1] > 0
    assert z.grad[2, 1] < 0
    assert torch.isfinite(z.grad).all()
    assert lr_at(144, cfg) == cfg["learning_rate"] and 0 < lr_at(2400, cfg) < lr_at(2399, cfg)


def test_schedule_cannot_add_validation_or_misroute_pairs():
    cfg = {**config()["fit"], "updates_per_epoch": 1}
    data = [View(Example(f"{g}{y}{i}", "root", g, y, "local", (), ((0, 2),), (1, 2), g == "R"))
            for i in range(5) for g in "DR" for y in (1, 0)]
    h = {x.key: i for i, x in enumerate(data) if not x.ex.y}
    order = batch_order(data, 2, cfg, h)
    assert order == batch_order(data, 2, cfg, h)
    assert [v.cell for v in order] == ["D1", "D0", "I1", "I0"] * 8
    assert sum(v.repeat == "hard" for v in order) == 6
    with pytest.raises(ValueError):
        batch_order(data, 2, cfg, {**h, "other": .1})
    with pytest.raises(ValueError):
        batch_order(data, 1, cfg, h)
    with pytest.raises(PermissionError):
        isolated({"fold": "val_select"}, None)


@pytest.mark.parametrize("key", ["test", "held_out_test", "heldout", "val_select", "train", "audit"])
def test_no_unscoped_loader(key):
    with pytest.raises(PermissionError):
        get_rows(key)
