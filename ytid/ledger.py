"""Ledger reconciling what GCS holds with what Kaggle has published.

Stored as ``ledger/ledger.json`` in the bucket:

* ``files``: every baseline and snapshot object ever sent to Kaggle.
* ``pending``: the last version sent, not yet seen live on Kaggle.
* ``published``: the last version confirmed live on Kaggle.

Kaggle processes a version after accepting it, so a version sent by one run
is confirmed by the next one.
"""
import json
from typing import Dict

from ytid.exceptions import StorageError

LEDGER_OBJECT = "ledger/ledger.json"


def load(client, bucket_name: str) -> dict:
    blob = client.bucket(bucket_name).blob(LEDGER_OBJECT)
    if not blob.exists():
        return {"files": {}, "pending": None, "published": None}
    return json.loads(blob.download_as_text())


def save(client, bucket_name: str, ledger: dict) -> None:
    blob = client.bucket(bucket_name).blob(LEDGER_OBJECT)
    blob.upload_from_string(
        json.dumps(ledger, indent=2, sort_keys=True),
        content_type="application/json",
    )


def check_storage(ledger: dict, blobs: Dict[str, object]) -> None:
    """Fail if a recorded object is gone from GCS or its content changed.

    Args:
        ledger: the loaded ledger.
        blobs: GCS blobs by object name.

    Raises:
        StorageError: listing every missing or changed object.
    """
    problems = []
    for name, entry in sorted(ledger["files"].items()):
        if name not in blobs:
            problems.append(f"{name} is missing")
        elif blobs[name].md5_hash != entry["md5"]:
            problems.append(f"{name} has changed")
    if problems:
        raise StorageError("GCS differs from the ledger: " + "; ".join(problems))


def confirm(ledger: dict, live_bytes: int, baseline_bytes: int, now: str) -> None:
    """Match the live Kaggle ``trending.csv`` against what was last sent.

    A pending version that is now live becomes published. A pending version
    that never landed is dropped, since every version is rebuilt in full.

    Args:
        ledger: the loaded ledger, updated in place.
        live_bytes: size of ``trending.csv`` currently on Kaggle.
        baseline_bytes: size of the baseline in GCS.
        now: ISO timestamp of this run.

    Raises:
        StorageError: if Kaggle holds something this pipeline did not send.
    """
    pending, published = ledger["pending"], ledger["published"]
    if pending and live_bytes == pending["bytes"]:
        ledger["published"] = {**pending, "confirmed_at": now}
        ledger["pending"] = None
        return

    expected = published["bytes"] if published else baseline_bytes
    if live_bytes != expected:
        raise StorageError(
            f"Kaggle trending.csv is {live_bytes} bytes, expected {expected}; "
            "not overwriting a version the ledger does not know about"
        )
    ledger["pending"] = None


def record(ledger: dict, blob, rows: int) -> None:
    """Add a GCS object to the ledger, keeping the entry it already has."""
    ledger["files"].setdefault(blob.name, {
        "md5": blob.md5_hash,
        "bytes": blob.size,
        "rows": rows,
        "uploaded_at": blob.time_created.isoformat(),
    })
