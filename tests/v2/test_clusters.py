from psxv2.clusters import connected, resample, sizes
from psxv2.observations import REFERENCE


def test_membership_and_bootstrap():
    rows = [{"text": "one two three four five six seven eight", "root": "a", "document": "d"},
            {"text": "unrelated one two three four five six seven eight", "root": "b", "document": "e"},
            {"text": "a different page", "root": "c", "document": "e"},
            {"text": "new", "root": "d2", "document": "zz"}]
    links = connected(rows)
    assert links == connected(rows[::-1])
    assert links["a"] == links["b"] == links["c"] != links["d2"]
    assert sizes(links.values())["largest"] == 3
    panel = []
    for i, row in enumerate(rows):
        scores = {k: float(i < 2).hex() for k in REFERENCE}
        scores["normalized"] = float(i >= 2).hex()
        panel.append(({**row, "y": int(i >= 2)}, {"views": [{"scores": scores}]}))
    result = resample(panel, links, [.001], 256)
    assert result == resample(panel, links, [.001], 256)
    assert result["diagnostics"]["mixed_clusters"] == 1
    assert result["empty_label_draws"] > 0
    assert not result["independence_established"]
