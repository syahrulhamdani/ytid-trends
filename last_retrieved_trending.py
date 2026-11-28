"""Script to check last retrievals across all timestamped trending files."""
import logging
from pathlib import Path

import pandas as pd

from ytid import config as c
from ytid.exceptions import ReadError
from ytid.logger import setup_logging


_LOGGER = logging.getLogger(__name__)

PATTERN = "trending_*.csv"


def load_trending(datadir) -> pd.DataFrame:
    """Load and concat every ``trending_*.csv`` snapshot file in datadir.

    Files are read in sorted (i.e. chronological) name order and
    ``trending_time`` is parsed by column name.
    """
    files = sorted(Path(datadir).glob(PATTERN))
    if not files:
        raise ReadError("No files matching %s in: %s" % (PATTERN, datadir))

    frames = [pd.read_csv(f, parse_dates=["trending_time"]) for f in files]
    _LOGGER.info("Loaded %d files from %s", len(files), datadir)
    return pd.concat(frames, ignore_index=True)


def last_retrieval_dates(df: pd.DataFrame, n: int = 5) -> list[str]:
    """Return the last n distinct retrieval dates as YYYYMMDD strings."""
    dates = df["trending_time"].dt.date.unique()[-n:]
    return [date.strftime("%Y%m%d") for date in dates]


def main():
    df = load_trending(c.DATADIR)
    _LOGGER.info(
        "Last 5 retrieval dates: %s", ", ".join(last_retrieval_dates(df))
    )


if __name__ == "__main__":
    setup_logging()
    main()
