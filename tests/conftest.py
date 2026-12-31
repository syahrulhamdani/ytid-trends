"""Shared fakes: an in-memory stand-in for the GCS client."""
import base64
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pytest


class FakeBlob:
    def __init__(self, store, name):
        self.store = store
        self.name = name

    @property
    def _data(self):
        return self.store[self.name]

    @property
    def size(self):
        return len(self._data)

    @property
    def md5_hash(self):
        return base64.b64encode(hashlib.md5(self._data).digest()).decode()

    @property
    def time_created(self):
        return datetime(2026, 1, 1, tzinfo=timezone.utc)

    def exists(self):
        return self.name in self.store

    def download_as_text(self):
        return self._data.decode()

    def download_to_filename(self, filename):
        Path(filename).write_bytes(self._data)

    def upload_from_string(self, data, content_type=None):
        self.store[self.name] = data.encode()


class FakeGCS:
    """Single-bucket client keeping objects in `store`."""

    def __init__(self):
        self.store = {}

    def bucket(self, name):
        return self

    def blob(self, name):
        return FakeBlob(self.store, name)

    def list_blobs(self, bucket_name, prefix=""):
        return [self.blob(n) for n in sorted(self.store) if n.startswith(prefix)]


@pytest.fixture
def gcs():
    return FakeGCS()
