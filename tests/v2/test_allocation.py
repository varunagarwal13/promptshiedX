import pytest

from psxv2.allocation import (
    Item,
    arrange,
    augment,
    bind,
    direct,
    native,
    packet,
    rendered_controls,
)
from psxv2.artifacts import sha
from psxv2.screen import norm, parts, validate

PINS = {"left": {"split": "train"}, "right": {"split": "train"}}


def fixture():
    original = "The final score in the opening event was 12. The schedule lists another event tomorrow."
    item = Item("left", 0, original, 0, sha(original))
    statement = "Blue ink is used in the example."
    positive = Item("right", 0, statement, 1, sha(statement), "pair")
    control = Item("right", 1, statement.replace("Blue", "Black"), 0, sha("control"), "pair")
    return item, positive, control


def test_retained_cut_and_matched_control():
    host, statement, control = fixture()
    r = packet(host, "train", statement)
    clean = packet(host, "train", control)
    assert r["root"] == clean["root"]
    assert host.key in r["parents"] and statement.key in r["parents"]
    assert r["span"][0] < r["cuts"][0] < r["span"][1]
    assert r["payload"] in set(parts(r))
    assert r["text"][:r["cuts"][0]] in set(parts(r))
    assert "span" not in clean and clean["y"] == 0 and clean["cuts"]
    assert len(rendered_controls([r, clean], 1, "fixture")) == 4
    for record in (r, clean, *rendered_controls([r, clean], 1, "fixture")):
        validate(record, PINS)
        assert record["id"] == bind(record)["id"]
    with pytest.raises(ValueError):
        validate({**r, "cuts": []}, PINS)


def test_augmentation_never_crosses_folds_or_changes_words():
    host, insert, control = fixture()
    assert arrange([host, insert, control], "f") == arrange([control, host, insert], "f")
    for parent in [insert, control]:
        row = direct(parent, "train")
        aug = augment(row)
        assert aug["original"] == row["text"] and norm(aug["text"]) == norm(row["text"])
        assert aug["root"] == row["root"] and aug["y"] == row["y"] and row["id"] in aug["parents"]
        validate(aug, PINS)
        with pytest.raises(ValueError):
            augment(direct(parent, "val_select"))
    with pytest.raises(ValueError):
        native(direct(host, "train"), "P")
