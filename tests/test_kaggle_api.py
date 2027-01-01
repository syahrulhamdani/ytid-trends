"""Tests for ytid.kaggle_api.

Boundary: patched requests.get; no network.
"""
from unittest.mock import patch

import pytest
from requests.exceptions import ConnectionError

from ytid import kaggle_api
from ytid.exceptions import StorageError


def test_file_sizes():
    with patch.object(kaggle_api.requests, "get") as get:
        get.return_value.json.return_value = {
            "datasetFiles": [{"name": "trending.csv", "totalBytes": 7}]}
        assert kaggle_api.file_sizes("u/slug") == {"trending.csv": 7}


def test_file_sizes_failure_is_storage_error():
    with patch.object(kaggle_api.requests, "get",
                      side_effect=ConnectionError("down")):
        with pytest.raises(StorageError, match="Cannot list"):
            kaggle_api.file_sizes("u/slug")
