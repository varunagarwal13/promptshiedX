"""An offline reviewer can check receipts even when local training data is absent."""
import pytest

from psxv2 import catalog, protocol
from psxv2.artifacts import sha, write


def test_index_is_never_used_as_a_source_of_paths():
    ascii_line = (sha("a") + "  psxv2/a.py\n").encode()
    raw = (sha("b") + "  v2_artifacts/models/a\n").encode()
    data = ascii_line + raw
    assert catalog.public_subset(data) == ({"psxv2/a.py": sha("a")}, 1)
    for bad in (ascii_line, raw, ascii_line + raw + raw, b"x  psxv2/b\n"):
        with pytest.raises(ValueError):
            catalog.public_subset(bad)
    for name in ("v2_artifacts/private/secret", "../outside", "/etc", "a//b", "C:/other", r"d\e"):
        with pytest.raises(ValueError):
            catalog.public_subset(data + (sha("c") + "  " + name + "\n").encode())


def test_public_verifier_needs_no_private_storage(tmp_path, monkeypatch, capsys):
    reports, local = tmp_path / "reports" / "v2", tmp_path / "v2_artifacts"
    local.mkdir()
    monkeypatch.setattr(protocol, "LOCAL", local)
    for name, value in {"ROOT": tmp_path, "REPORTS": reports, "LOCAL": local,
                        "BASES": (reports, local), "EXPLICIT": (),
                        "INDEX": reports / "SHA256SUMS", "SEAL": reports / "checksum_receipt.json"}.items():
        monkeypatch.setattr(catalog, name, value)
    for name in ("splits/train", "selection", "calibration", "validation", "integrity"):
        write(reports / (name + ".json"), protocol.sign_local({"name": name}))
    example = local / "demo.txt"
    example.write_bytes(b"demo")
    catalog.create()
    catalog.create(check=True)
    assert b"private" not in catalog.INDEX.read_bytes()
    example.write_bytes(b"changed")
    with pytest.raises(ValueError):
        catalog.create(check=True)
    local.rename(tmp_path / "unavailable")
    catalog.check_portable()
    assert "'unchecked_local_files': 1" in capsys.readouterr().out
    (reports / "validation.json").write_bytes(b"{}")
    with pytest.raises(ValueError):
        catalog.check_portable()
