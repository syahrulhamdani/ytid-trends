"""Daily entry point: retrieve trending videos, then optionally upload to GCS.

With GCS_UPLOAD unset this behaves exactly like ``main.py``.
"""
import logging

import main as main_module
from ytid import config, storage
from ytid.logger import setup_logging

_LOGGER = logging.getLogger("daily")


def run():
    path = main_module.main()
    if not config.GCS_UPLOAD:
        _LOGGER.info("GCS_UPLOAD not set; keeping local CSV only")
        return
    client = storage.client(config.GCS_PROJECT)
    storage.publish(client, config.GCS_BUCKET, config.GCS_LOCATION,
                    path.as_posix())


if __name__ == "__main__":
    setup_logging(config.LOG_LEVEL)
    run()
