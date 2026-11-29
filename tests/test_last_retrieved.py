"""Tests for last_retrieved_trending.

Boundary: reads timestamped retrieval CSVs from tmp_path; no network, no keys.
"""
import pandas as pd
import pytest

from last_retrieved_trending import last_retrieval_dates, load_trending
from ytid.exceptions import ReadError


def _write(path, rows, columns=("trending_time", "video_id")):
    pd.DataFrame(rows, columns=list(columns)).to_csv(path, index=False)


def test_raises_read_error_when_no_files(tmp_path):
    with pytest.raises(ReadError):
        load_trending(tmp_path)


def test_ignores_non_matching_files(tmp_path):
    _write(tmp_path / "other.csv", [("2024-01-01 00:00:00", "x")])
    with pytest.raises(ReadError):
        load_trending(tmp_path)


def test_concatenates_all_timestamped_files_in_sorted_order(tmp_path):
    _write(tmp_path / "trending_20240102.0100.csv", [("2024-01-02 01:00:00", "b")])
    _write(tmp_path / "trending_20240101.0100.csv", [("2024-01-01 01:00:00", "a")])
    df = load_trending(tmp_path)
    assert list(df.video_id) == ["a", "b"]


def test_parses_trending_time_by_name_not_position(tmp_path):
    _write(
        tmp_path / "trending_20240101.0100.csv",
        [("a", "2024-01-01 01:00:00")],
        columns=("video_id", "trending_time"),
    )
    _write(
        tmp_path / "trending_20240102.0100.csv",
        [("b", "2024-01-02 01:00:00")],
        columns=("video_id", "trending_time"),
    )
    df = load_trending(tmp_path)
    assert pd.api.types.is_datetime64_any_dtype(df["trending_time"])


def test_last_retrieval_dates_returns_last_five_distinct(tmp_path):
    for day in range(1, 8):
        _write(
            tmp_path / f"trending_2024010{day}.0100.csv",
            [(f"2024-01-0{day} 01:00:00", "a"), (f"2024-01-0{day} 01:00:00", "b")],
        )
    dates = last_retrieval_dates(load_trending(tmp_path))
    assert dates == ["20240103", "20240104", "20240105", "20240106", "20240107"]
