"""Tests for ytid.storage.

Boundary: a mocked google.cloud.storage Client; no network, no credentials.
"""
import json
from unittest.mock import MagicMock, patch

import pytest
from google.api_core.exceptions import Conflict, Forbidden

from ytid import storage
from ytid.exceptions import StorageError


def _client(prefixes=(), bucket_exists=True):
    client = MagicMock()
    bucket = MagicMock()
    bucket.exists.return_value = bucket_exists
    client.bucket.return_value = bucket
    iterator = MagicMock()
    iterator.__iter__.return_value = iter([])
    iterator.prefixes = set(prefixes)
    client.list_blobs.return_value = iterator
    return client, bucket


def test_ensure_bucket_skips_creation_when_present():
    client, bucket = _client()
    storage.ensure_bucket(client, "b", "asia-southeast2")
    client.create_bucket.assert_not_called()


def test_ensure_bucket_creates_with_uniform_access():
    client, bucket = _client()
    bucket.exists.side_effect = [False, True]
    storage.ensure_bucket(client, "b", "asia-southeast2")
    (created,), kwargs = client.create_bucket.call_args
    assert kwargs["location"] == "asia-southeast2"
    assert created.iam_configuration.uniform_bucket_level_access_enabled


def test_ensure_bucket_name_collision_is_clear_error():
    client, bucket = _client()
    bucket.exists.return_value = False
    client.create_bucket.side_effect = Conflict("taken")
    with pytest.raises(StorageError, match="globally unique"):
        storage.ensure_bucket(client, "b", "asia-southeast2")


def test_ensure_bucket_permission_error():
    client, bucket = _client()
    bucket.exists.return_value = False
    client.create_bucket.side_effect = Forbidden("no")
    with pytest.raises(StorageError, match="permission"):
        storage.ensure_bucket(client, "b", "asia-southeast2")


def test_ensure_bucket_asserts_existence_after_create():
    client, bucket = _client()
    bucket.exists.return_value = False  # still missing after create
    with pytest.raises(StorageError, match="does not exist"):
        storage.ensure_bucket(client, "b", "asia-southeast2")


def test_list_partitions_sorted():
    client, _ = _client(prefixes={"trending/dt=2026-01-02/",
                                  "trending/dt=2026-01-01/", "trending/x/"})
    assert storage.list_partitions(client, "b") == ["2026-01-01", "2026-01-02"]


def test_latest_previous_partition_excludes_current_and_later():
    client, _ = _client(prefixes={"trending/dt=2026-01-01/",
                                  "trending/dt=2026-01-02/",
                                  "trending/dt=2026-01-03/"})
    assert storage.latest_previous_partition(
        client, "b", "2026-01-03") == "2026-01-02"
    assert storage.latest_previous_partition(client, "b", "2026-01-01") is None


def test_partition_from_filename():
    assert storage.partition_from_filename(
        "data/trending_20260102.0000.csv") == "2026-01-02"
    with pytest.raises(StorageError):
        storage.partition_from_filename("weird.csv")


def test_upload_trending_path_and_return():
    client, bucket = _client()
    name = storage.upload_trending(
        client, "b", "data/trending_20260102.0000.csv")
    assert name == "trending/dt=2026-01-02/trending_20260102.0000.csv"
    bucket.blob.assert_called_once_with(name)
    bucket.blob.return_value.upload_from_filename.assert_called_once_with(
        "data/trending_20260102.0000.csv")


def test_publish_ensures_then_uploads():
    client, bucket = _client(prefixes={"trending/dt=2026-01-01/"})
    name = storage.publish(client, "b", "asia-southeast2",
                           "data/trending_20260102.0000.csv")
    assert name.endswith("trending_20260102.0000.csv")
    bucket.blob.return_value.upload_from_filename.assert_called_once()


def test_publish_does_not_upload_when_bucket_missing():
    client, bucket = _client()
    bucket.exists.return_value = False
    with pytest.raises(StorageError):
        storage.publish(client, "b", "asia-southeast2",
                        "data/trending_20260102.0000.csv")
    bucket.blob.assert_not_called()


def test_list_objects_by_name(gcs):
    gcs.store.update({"trending/a.csv": b"", "baseline/b.csv": b""})
    assert list(storage.list_objects(gcs, "b", "trending/")) == ["trending/a.csv"]


def test_publish_uploads_even_if_listing_fails():
    client, bucket = _client()
    client.list_blobs.side_effect = Forbidden("no")
    storage.publish(client, "b", "asia-southeast2",
                    "data/trending_20260102.0000.csv")
    bucket.blob.return_value.upload_from_filename.assert_called_once()


def test_write_kaggle_metadata(tmp_path):
    storage.write_kaggle_metadata(tmp_path, "u/slug")
    meta = json.loads((tmp_path / "dataset-metadata.json").read_text())
    assert meta == {"id": "u/slug"}


@pytest.mark.parametrize("configured, passed", [("", None), ("p", "p")])
def test_client_project_falls_back_to_credentials(configured, passed):
    with patch.object(storage.gcs, "Client") as gcs_client:
        storage.client(configured)
    gcs_client.assert_called_once_with(project=passed)
