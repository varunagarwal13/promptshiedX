import numpy as np
import pytest

from psx25.fixed_interval import component_samples


def test_paired_draws_match_expanded_component_resampling_with_missing_classes():
    # One mixed component plus a pure clean and a pure positive component.
    group = ["b", "a", "b", "c", "b", "a"]
    label = [0, 1, 1, 0, 1, 1]
    hits = [[True, False, False, True], [False, True, True, False]]
    expected = []
    for a, b, c in np.random.default_rng(9).multinomial(3, [1/3]*3, size=512):
        if b+c > 0 and a+b > 0:
            expected.append([a/(a+b), b/(a+b)])
    actual = component_samples(group, label, hits, 9, 512)
    assert len(expected) < 512
    np.testing.assert_array_equal(actual, expected)
    np.testing.assert_array_equal(actual, component_samples(group, label, hits, 9, 512))


def test_invalid_support_and_unaligned_predictions_rejected():
    for groups, labels, masks in ((["a", "a"], [0, 1], [[True]]),
                                  (["a", "b"], [1, 1], [[True, True]]),
                                  (["a", "b"], [0, 1], [[True, True]])):
        with pytest.raises(ValueError):
            component_samples(groups, labels, masks, 4, 32)
