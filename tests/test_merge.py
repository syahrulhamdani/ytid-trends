"""Tests for ytid.merge.

Boundary: CSV files on disk; no network.
"""
import pytest

from ytid import merge
from ytid.exceptions import StorageError


def _write(path, data):
    path.write_bytes(data)
    return path


def test_merge_appends_rows_and_keeps_values_verbatim(tmp_path):
    base = _write(tmp_path / "base.csv", b'a,b\n1.0,"x\ny"')
    snap = _write(tmp_path / "s.csv", b"a,b\n2,z\n")
    merge.merge_csv(base, [snap], tmp_path / "out.csv")
    assert (tmp_path / "out.csv").read_bytes() == b'a,b\n1.0,"x\ny"\n2,z\n'
    assert merge.count_rows(tmp_path / "out.csv") == 2


def test_merge_rejects_different_columns(tmp_path):
    base = _write(tmp_path / "base.csv", b"a,b\n1,2\n")
    snap = _write(tmp_path / "s.csv", b"b,a\n2,1\n")
    with pytest.raises(StorageError, match="s.csv"):
        merge.merge_csv(base, [snap], tmp_path / "out.csv")
