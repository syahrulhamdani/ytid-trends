"""Tests for sync_kaggle.stage and the ledger it keeps.

Boundary: fake GCS client and a patched Kaggle file listing; no network.
"""
import json
from unittest.mock import patch

import pytest

import sync_kaggle
from ytid import ledger
from ytid.exceptions import StorageError

BASE = b"a,b\n1,2\n"
DAY1 = "trending/dt=2026-01-01/trending_20260101.0000.csv"
DAY2 = "trending/dt=2026-01-02/trending_20260102.0000.csv"


@pytest.fixture
def seeded(gcs):
    gcs.store.update({
        "baseline/trending.csv": BASE,
        "baseline/category.json": b"{}",
        DAY1: b"a,b\n3,4\n",
    })
    return gcs


def _stage(gcs, dest, live_bytes):
    with patch.object(sync_kaggle.storage, "client", return_value=gcs), \
         patch.object(sync_kaggle.kaggle_api, "file_sizes",
                      return_value={"trending.csv": live_bytes}):
        sync_kaggle.stage(dest.as_posix())


def _ledger(gcs):
    return json.loads(gcs.store[ledger.LEDGER_OBJECT])


def test_first_run_stages_published_layout(seeded, tmp_path):
    _stage(seeded, tmp_path, len(BASE))
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "category.json", "dataset-metadata.json", "trending.csv"]
    assert (tmp_path / "trending.csv").read_bytes() == b"a,b\n1,2\n3,4\n"
    state = _ledger(seeded)
    assert state["pending"]["rows"] == 2
    assert state["files"][DAY1]["rows"] == 1
    assert state["published"] is None


def test_next_run_confirms_the_pending_version(seeded, tmp_path):
    _stage(seeded, tmp_path / "one", len(BASE))
    sent = _ledger(seeded)["pending"]["bytes"]
    seeded.store[DAY2] = b"a,b\n5,6\n"
    _stage(seeded, tmp_path / "two", sent)
    state = _ledger(seeded)
    assert state["published"]["bytes"] == sent
    assert state["pending"]["rows"] == 3


def test_version_that_never_landed_is_sent_again(seeded, tmp_path):
    _stage(seeded, tmp_path / "one", len(BASE))
    _stage(seeded, tmp_path / "two", len(BASE))
    state = _ledger(seeded)
    assert state["published"] is None
    assert state["pending"]["rows"] == 2


def test_refuses_without_baseline(gcs, tmp_path):
    gcs.store[DAY1] = b"a,b\n3,4\n"
    with pytest.raises(StorageError, match="seed the baseline"):
        _stage(gcs, tmp_path, len(BASE))


def test_refuses_unknown_kaggle_version(seeded, tmp_path):
    with pytest.raises(StorageError, match="not overwriting"):
        _stage(seeded, tmp_path, 999)
    assert ledger.LEDGER_OBJECT not in seeded.store


@pytest.mark.parametrize("change", ["missing", "changed"])
def test_refuses_when_recorded_snapshot_differs(seeded, tmp_path, change):
    _stage(seeded, tmp_path / "one", len(BASE))
    if change == "missing":
        del seeded.store[DAY1]
    else:
        seeded.store[DAY1] = b"a,b\n9,9\n"
    with pytest.raises(StorageError, match=change):
        _stage(seeded, tmp_path / "two", len(BASE))
