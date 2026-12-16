
import pytest

from psxv2.observations import SYSTEMS


def test_calibration_choices_never_export_thresholds_to_roc():
    from psxv2.analysis import curve
    panel = []
    for j, label in enumerate([0, 0, 0, 1, 1, 1]):
        scores = {k: float(j % 4).hex() for k in SYSTEMS}
        panel.append(({"root": str(j), "y": label}, {"views": [{"scores": scores}]}))
    report = curve(panel, [.0002, .001, .005], reps=12)
    assert "hex_value" not in str(report)
    assert "threshold" not in str(report)
    assert report["n0"] == report["n1"] == 3


def test_rank_diagnostic_matches_paired_cells():
    from psxv2.error_analysis import contrast
    from psxv2.observations import REFERENCE
    panel = []
    for i, (y, v, b) in enumerate(((0, .35, .21), (0, .4, .32), (1, .9, .22), (1, .2, .82))):
        row = {"root": str(i), "y": y, "sources": ["fixture"],
               "provenance": [{"style": "example"}]}
        scores = {"normalized": v.hex(), **{key: b.hex() for key in REFERENCE}}
        panel.append((row, {"views": [{"scores": scores}]}))
    panel[-1][1]["views"][0]["contains_full_support"] = {"local": True}
    obs = contrast(panel, [.001], {str(i): "shared" for i in range(4)})[0]
    assert obs["matched_cases"][REFERENCE[0]]["v2_full_support"] == {"control_only": 1}
    assert obs["matched_cases"][REFERENCE[0]]["largest_positive_component"] == {
        "control_only": 1, "v2_only": 1}
    assert obs["matched_cases"][REFERENCE[0]]["shared_fp"] == 0
    assert obs["systems"]["normalized"]["tp"] == 1
    assert obs["matched_cases"][REFERENCE[0]]["v2_only"] == 1
    assert obs["matched_cases"][REFERENCE[0]]["control_only"] == 1
    assert obs["matched_cases"][REFERENCE[0]]["by_positive_style"]["example"]["net_hits"] == 0


def test_same_host_and_selector_tiebreak():
    from psxv2.diagnostics import same_host
    from psxv2.freeze import choose
    from psxv2.risk import Threshold
    t = Threshold("R", .005, .05 / 120, 12000, 35, 11965, (.5).hex(), .005, 20, 10,
                  0, "method", "calib", "fixture")
    thresholds = {k: t for k in SYSTEMS}
    host = {"document": "b", "host": "fixture", "root": "anchor"}
    control = {**host, "role": "replacement_control", "y": 0}
    attack = {**host, "role": "insert", "y": 1}
    def item(z):
        return {"views": [{"scores": {k: z.hex() for k in SYSTEMS}}]}
    result = same_host([(attack, item(.6))], [(control, item(.3))], thresholds)
    assert result["normalized"]["attack_only"] == 1
    with pytest.raises(ValueError):
        same_host([(attack, item(.6))], [({**control, "document": "a"}, item(.3))], thresholds)
    a = {"pass": False, "attempt": 1, "selection_score": [-.1, .2]}
    b = {"pass": False, "attempt": 2, "selection_score": [-.1, .2]}
    assert choose([a, b]) == a
    assert choose([a, {**b, "selection_score": [-.09, .01]}])["attempt"] == 2
    with pytest.raises(RuntimeError):
        choose([{**a, "pass": True}, b])


def test_multiple_missing_scoring_views_do_not_become_false_negatives_on_clean():
    from psxv2.analysis import outcome
    from psxv2.risk import Threshold
    t = Threshold("R", .005, .05 / 120, 12000, 35, 11965, (.5).hex(), .005, 20, 10,
                  0, "method", "calib", "fixture")
    record = {"views": [{"scores": {"normalized": (.4).hex()}},
                        {"scores": {"normalized": "inf"}}]}
    rows = [({"y": 0}, record), ({"y": 1}, record)]
    primary = outcome(rows, "normalized", t)
    worst = outcome(rows, "normalized", t, worst=True)
    assert primary["fp"] == primary["tp"] == 0
    assert worst["fp"] == 1 and worst["tp"] == 0 and worst["forced"] == 2
