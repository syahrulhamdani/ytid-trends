"""Tests for the YouTube Data API client (mocked HTTP boundary)."""
import logging
from unittest.mock import MagicMock, patch

import pytest
import requests

from ytid import YouTube
from ytid.exceptions import ReadError, YoutubeError

KEY = "SECRET-KEY-123"
URL = "https://example.test/videos"


def _response(json_data=None, status=200):
    res = MagicMock()
    res.status_code = status
    res.json.return_value = json_data if json_data is not None else {}
    if status >= 400:
        res.raise_for_status.side_effect = requests.HTTPError(
            f"{status} Error for url: {URL}?key={KEY}", response=res)
    return res


def _video(vid="a"):
    return {"id": vid, "snippet": {}, "contentDetails": {}, "statistics": {}}


@pytest.fixture
def client():
    return YouTube(url=URL, api_key=KEY)


def test_http_error_does_not_leak_api_key(client, caplog):
    with patch("ytid.requests.get", return_value=_response(status=500)):
        with caplog.at_level(logging.DEBUG), pytest.raises(ReadError) as exc:
            client.get_trendings()
    assert KEY not in str(exc.value)
    assert KEY not in caplog.text


def test_error_does_not_chain_original_exception(client):
    with patch("ytid.requests.get", return_value=_response(status=500)):
        with pytest.raises(ReadError) as exc:
            client.get_trendings()
    assert exc.value.__cause__ is None
    assert exc.value.__suppress_context__


def test_quota_error_surfaces_api_message(client):
    body = {"error": {"code": 403, "message": "quotaExceeded: daily limit"}}
    with patch("ytid.requests.get", return_value=_response(body, 403)):
        with pytest.raises(ReadError) as exc:
            client.get_trendings()
    assert "quotaExceeded" in str(exc.value)
    assert KEY not in str(exc.value)


def test_connection_error_is_wrapped(client):
    err = requests.ConnectionError(f"boom {URL}?key={KEY}")
    with patch("ytid.requests.get", side_effect=err):
        with pytest.raises(ReadError) as exc:
            client.get_trendings()
    assert KEY not in str(exc.value)


def test_missing_items_returns_empty_list(client):
    with patch("ytid.requests.get", return_value=_response({})):
        assert client.get_trendings() == []


def test_pagination_collects_all_pages(client):
    pages = [
        _response({"items": [_video("a")], "nextPageToken": "t"}),
        _response({"items": [_video("b")]}),
    ]
    with patch("ytid.requests.get", side_effect=pages):
        videos = client.get_trendings()
    assert [v.id for v in videos] == ["a", "b"]


def test_empty_later_page_does_not_crash(client):
    pages = [
        _response({"items": [_video("a")], "nextPageToken": "t"}),
        _response({}),
    ]
    with patch("ytid.requests.get", side_effect=pages):
        assert [v.id for v in client.get_trendings()] == ["a"]


@pytest.mark.parametrize("url,key", [("", KEY), (URL, ""), ("", "")])
def test_missing_config_fails_fast(url, key):
    with pytest.raises(YoutubeError):
        YouTube(url=url, api_key=key)


def test_missing_config_error_hints_env_file():
    with pytest.raises(YoutubeError, match="--env-file"):
        YouTube(url="", api_key="")
