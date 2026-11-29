"""Google Cloud Storage as the system of record for retrievals.

Layout: ``trending/dt=YYYY-MM-DD/trending_<YYYYMMDD.HHMM>.csv`` where the
date is the Jakarta date of the dataset version.
"""
import json
import logging
import re
from pathlib import Path
from typing import List, Optional

from google.api_core.exceptions import Conflict, Forbidden
from google.cloud import storage as gcs

from ytid.exceptions import StorageError

_LOGGER = logging.getLogger(__name__)

PREFIX = "trending/"
_PARTITION_RE = re.compile(r"^trending/dt=(\d{4}-\d{2}-\d{2})/$")
_FILENAME_RE = re.compile(r"trending_(\d{4})(\d{2})(\d{2})\.\d{4}\.csv$")


def client(project: str) -> gcs.Client:
    return gcs.Client(project=project)


def ensure_bucket(client, name: str, location: str) -> None:
    """Create the bucket if missing (uniform bucket-level access), then
    assert it exists."""
    bucket = client.bucket(name)
    if not bucket.exists():
        _LOGGER.info("Bucket %s missing, creating in %s", name, location)
        bucket.iam_configuration.uniform_bucket_level_access_enabled = True
        try:
            client.create_bucket(bucket, location=location)
        except Conflict:
            raise StorageError(
                f"Bucket name '{name}' is already taken; bucket names are "
                "globally unique, choose another GCS_BUCKET"
            ) from None
        except Forbidden as exc:
            raise StorageError(
                f"Missing permission to create bucket '{name}': {exc}"
            ) from None
    if not bucket.exists():
        raise StorageError(f"Bucket '{name}' does not exist after creation")


def list_partitions(client, bucket_name: str) -> List[str]:
    """Return existing ``dt=`` partition dates, ascending."""
    iterator = client.list_blobs(bucket_name, prefix=PREFIX, delimiter="/")
    list(iterator)  # prefixes are only populated after iterating
    found = []
    for prefix in iterator.prefixes:
        match = _PARTITION_RE.match(prefix)
        if match:
            found.append(match.group(1))
    return sorted(found)


def latest_previous_partition(client, bucket_name: str,
                              current: str) -> Optional[str]:
    earlier = [p for p in list_partitions(client, bucket_name) if p < current]
    return earlier[-1] if earlier else None


def partition_from_filename(path: str) -> str:
    match = _FILENAME_RE.search(Path(path).name)
    if not match:
        raise StorageError(f"Cannot derive partition from filename: {path}")
    return "-".join(match.groups())


def upload_trending(client, bucket_name: str, path: str) -> str:
    partition = partition_from_filename(path)
    name = f"{PREFIX}dt={partition}/{Path(path).name}"
    client.bucket(bucket_name).blob(name).upload_from_filename(path)
    return name


def publish(client, bucket_name: str, location: str, path: str) -> str:
    """Ensure the bucket, log the latest previous partition, upload."""
    ensure_bucket(client, bucket_name, location)
    current = partition_from_filename(path)
    previous = latest_previous_partition(client, bucket_name, current)
    _LOGGER.info("Latest previous partition before %s: %s", current,
                 previous or "none (first run)")
    name = upload_trending(client, bucket_name, path)
    _LOGGER.info("Uploaded gs://%s/%s", bucket_name, name)
    return name


def download_all(client, bucket_name: str, dest) -> List[Path]:
    """Download every retrieval CSV in the bucket (full history) into dest."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    paths = []
    for blob in client.list_blobs(bucket_name, prefix=PREFIX):
        if not blob.name.endswith(".csv"):
            continue
        target = dest / Path(blob.name).name
        blob.download_to_filename(target.as_posix())
        paths.append(target)
    return paths


def write_kaggle_metadata(dest, dataset_id: str) -> Path:
    """Write the minimal metadata a `kaggle datasets version` needs (id)."""
    path = Path(dest) / "dataset-metadata.json"
    path.write_text(json.dumps({"id": dataset_id}))
    return path
