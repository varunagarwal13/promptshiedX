from types import SimpleNamespace

import pytest
import torch

from psx25.base import config
from psx25.sampling import View
from psx25.train import training_epoch
from psxv2.schedule import Example


class MockModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.weight = torch.nn.Parameter(torch.zeros(1, 4))

    def forward(self, input_ids, attention_mask):
        assert input_ids.shape == attention_mask.shape == (4, 256)
        return SimpleNamespace(logits=input_ids[:, 0, None].float() * self.weight)


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA pack-and-slice regression")
def test_first_effective_batch_uses_four_route_labels():
    cfg = config()["fit"]
    rows = [View(Example(f"{g}{y}", "root", g, y, "local", (), ((0, 1),), (y+1, 3), g == "R"))
            for g in ("D", "R") for y in (1, 0)] * 8
    model = MockModel().to("cuda")
    opt = torch.optim.SGD(model.parameters(), lr=.1)
    steps, info = training_epoch(model, opt, SimpleNamespace(pad=0), rows, cfg, 1)
    assert info["examples"] == 32 and len(steps) == 1
    assert torch.all(model.weight[:, (1, 3)] > 0) and torch.all(model.weight[:, (0, 2)] < 0)
