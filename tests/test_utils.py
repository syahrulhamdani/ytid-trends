"""Tests for common.utils.save_to_csv.

Boundary: filesystem writes under tmp_path; no network.
"""
import pandas as pd
import pytest

from common.utils import save_to_csv


@pytest.fixture
def df():
    return pd.DataFrame({"video_id": ["a", "b"], "view": [1, 2]})


def test_bare_filename_is_written_in_cwd(tmp_path, monkeypatch, df):
    monkeypatch.chdir(tmp_path)
    save_to_csv(df, "trending.csv")
    assert pd.read_csv(tmp_path / "trending.csv").shape == (2, 2)


def test_nested_dir_is_created(tmp_path, df):
    target = tmp_path / "a" / "b" / "trending.csv"
    save_to_csv(df, target.as_posix())
    assert target.exists()


def test_append_with_matching_columns(tmp_path, df):
    target = tmp_path / "trending.csv"
    save_to_csv(df, target.as_posix())
    save_to_csv(df, target.as_posix())
    assert pd.read_csv(target).shape == (4, 2)


def test_append_with_mismatched_columns_raises(tmp_path, df):
    target = tmp_path / "trending.csv"
    save_to_csv(df, target.as_posix())
    other = pd.DataFrame({"video_id": ["c"], "like": [3]})
    with pytest.raises(ValueError):
        save_to_csv(other, target.as_posix())
    assert pd.read_csv(target).shape == (2, 2)


def test_empty_existing_file_is_treated_as_new(tmp_path, df):
    target = tmp_path / "trending.csv"
    target.touch()
    save_to_csv(df, target.as_posix())
    assert pd.read_csv(target).shape == (2, 2)
