"""Tests for common.video.Video thumbnail handling."""
from common.video import Video


def _video(thumbnails):
    snippet = {"title": "t"}
    if thumbnails is not None:
        snippet["thumbnails"] = thumbnails
    return Video(id="abc", snippet=snippet, content_detail={}, statistic={})


def _thumb(name):
    return {"url": f"http://x/{name}.jpg", "width": 1, "height": 2}


def test_prefers_high_thumbnail():
    d = _video({"high": _thumb("high"), "default": _thumb("default")}).to_dict()
    assert d["thumbnail_url"] == "http://x/high.jpg"


def test_falls_back_to_default_when_high_missing():
    d = _video({"default": _thumb("default")}).to_dict()
    assert d["thumbnail_url"] == "http://x/default.jpg"
    assert d["thumbnail_width"] == 1
    assert d["thumbnail_height"] == 2


def test_falls_back_to_medium_before_default():
    d = _video({"medium": _thumb("medium"),
                "default": _thumb("default")}).to_dict()
    assert d["thumbnail_url"] == "http://x/medium.jpg"


def test_no_thumbnails_gives_none():
    for thumbs in (None, {}):
        d = _video(thumbs).to_dict()
        assert d["thumbnail_url"] is None
        assert d["thumbnail_width"] is None
        assert d["thumbnail_height"] is None
