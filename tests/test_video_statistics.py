"""Tests for the statistics columns emitted by Video.to_dict.

Boundary: Video.to_dict only; no network, no filesystem.
"""
from common.video import Video

THUMB = {"high": {"url": "u", "width": 1, "height": 1}}


def make_video(statistic):
    return Video(
        id="abc",
        snippet={"thumbnails": THUMB},
        content_detail={},
        statistic=statistic,
    )


def test_missing_dislike_count_yields_none_but_keeps_column():
    row = make_video({"viewCount": "10", "favoriteCount": "0"}).to_dict()
    assert "dislike" in row
    assert row["dislike"] is None


def test_statistic_columns_keep_schema_order():
    row = make_video({"viewCount": "1"}).to_dict()
    stats = ["view", "like", "dislike", "favorite", "comment"]
    assert [k for k in row if k in stats] == stats


def test_deprecated_statistics_are_declared():
    from common.video import DEPRECATED_STATISTICS
    assert DEPRECATED_STATISTICS == ("dislike", "favorite")
