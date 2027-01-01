"""Reconcile GCS with Kaggle and stage the next Kaggle dataset version.

The staged version keeps the published layout: one ``trending.csv`` (baseline
plus every daily snapshot) and ``category.json``.

Usage: python sync_kaggle.py <output_dir>
Then: kaggle datasets version -p <output_dir> -m "<notes>"
"""
import logging
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from ytid import config, kaggle_api, ledger, merge, storage
from ytid.exceptions import StorageError
from ytid.logger import setup_logging

_LOGGER = logging.getLogger("sync_kaggle")

BASELINE_CSV = "baseline/trending.csv"
BASELINE_CATEGORY = "baseline/category.json"


def stage(dest: str) -> None:
    """Stage a new version in `dest` and record it as pending in the ledger.

    Args:
        dest: directory that will be uploaded to Kaggle.

    Raises:
        StorageError: if GCS, the ledger and Kaggle disagree in a way that
            publishing could lose data.
    """
    client = storage.client(config.GCS_PROJECT)
    bucket = config.GCS_BUCKET
    blobs = {
        **storage.list_objects(client, bucket, "baseline/"),
        **storage.list_objects(client, bucket, storage.PREFIX),
    }
    for name in (BASELINE_CSV, BASELINE_CATEGORY):
        if name not in blobs:
            raise StorageError(
                f"gs://{bucket}/{name} is missing; seed the baseline first "
                "(docs/deploy/gcp-setup.md)"
            )
    snapshots = sorted(
        name for name in blobs
        if name.startswith(storage.PREFIX) and name.endswith(".csv")
    )

    state = ledger.load(client, bucket)
    now = datetime.now(timezone.utc).isoformat()
    ledger.check_storage(state, blobs)
    sizes = kaggle_api.file_sizes(config.KAGGLE_DATASET, config.KAGGLE_API_TOKEN)
    live = sizes.get("trending.csv", 0)
    ledger.confirm(state, live, blobs[BASELINE_CSV].size, now)

    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    merged = dest / "trending.csv"
    with tempfile.TemporaryDirectory() as tmp:
        sources = [BASELINE_CSV, *snapshots]
        paths = []
        for name in sources:
            path = Path(tmp) / Path(name).name
            blobs[name].download_to_filename(path.as_posix())
            paths.append(path)
        merge.merge_csv(paths[0], paths[1:], merged)

        for name, path in zip(sources, paths):
            known = state["files"].get(name)
            rows = known["rows"] if known else merge.count_rows(path)
            ledger.record(state, blobs[name], rows)
    ledger.record(state, blobs[BASELINE_CATEGORY], rows=0)
    blobs[BASELINE_CATEGORY].download_to_filename(
        (dest / "category.json").as_posix()
    )

    total = sum(state["files"][name]["rows"] for name in sources)
    merged_rows = merge.count_rows(merged)
    if merged_rows != total:
        raise StorageError(
            f"Merged file has {merged_rows} rows, the ledger expects {total}"
        )

    state["pending"] = {
        "bytes": merged.stat().st_size,
        "rows": merged_rows,
        "snapshots": len(snapshots),
        "sent_at": now,
    }
    storage.write_kaggle_metadata(dest, config.KAGGLE_DATASET)
    ledger.save(client, bucket, state)
    _LOGGER.info("Staged %d rows (%d snapshots) in %s",
                 merged_rows, len(snapshots), dest)


if __name__ == "__main__":
    setup_logging(config.LOG_LEVEL)
    stage(sys.argv[1])
