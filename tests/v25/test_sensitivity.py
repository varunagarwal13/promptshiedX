import pytest

from psx25.sensitivity import exclude_largest
from psx25.tail_followup import rank_bounds


def test_exclude_whole_linked_component_and_lexicographic_tie():
    labels = [0, 0, 0, 1, 1, 1, 1]
    panel = [({"root": str(j), "y": label}, {}) for j, label in enumerate(labels)]
    links = dict(zip((str(j) for j in range(len(panel))), "bacabba", strict=True))
    kept, dropped, leader = exclude_largest(panel, links)
    assert leader == "a" and len(kept) == 4 and len(dropped) == 3
    assert {r["root"] for r, _ in dropped} == {"1", "3", "6"}
    with pytest.raises(ValueError, match="Too few attack components"):
        exclude_largest(panel, dict.fromkeys(links, "a"))


def test_audited_negative_ranks_have_exact_tie_bounds():
    series = [-4, 1, 1, 2]
    assert rank_bounds(series, 2) == [1, 1]
    assert rank_bounds(series, 1) == [2, 3]
    assert rank_bounds(series, -4) == [4, 4]
    with pytest.raises(ValueError, match="missing"):
        rank_bounds(series, 0)
