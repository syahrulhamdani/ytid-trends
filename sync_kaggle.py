"""Stage the full GCS history for a Kaggle dataset version.

Usage: python sync_kaggle.py <output_dir>
Then: kaggle datasets version -p <output_dir> -m "<notes>"
"""
import logging
import sys

from ytid import config, storage
from ytid.logger import setup_logging

_LOGGER = logging.getLogger("sync_kaggle")


def stage(dest: str):
    client = storage.client(config.GCS_PROJECT)
    paths = storage.download_all(client, config.GCS_BUCKET, dest)
    if not paths:
        raise SystemExit("No CSVs found in GCS; refusing to publish empty version")
    storage.write_kaggle_metadata(dest, config.KAGGLE_DATASET)
    _LOGGER.info("Staged %d CSV files in %s", len(paths), dest)


if __name__ == "__main__":
    setup_logging(config.LOG_LEVEL)
    stage(sys.argv[1])
