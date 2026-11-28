"""Module consists of utility functions."""
from pathlib import Path

import pandas as pd


def save_to_csv(data: pd.DataFrame, filename: str = "trending.csv"):
    """Save data as csv, creating parent directories if needed.

    If the file already exists, the data is appended without a header,
    provided its columns match the existing header.

    Args:
        data (pd.DataFrame): data to be saved.
        filename (str): path of the csv file. Default is to save as
            `trending.csv` in the current dir.

    Raises:
        ValueError: if appending to an existing file whose header
            differs from the columns of `data`.
    """
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists() or path.stat().st_size == 0:
        data.to_csv(path, index=False)
        return

    existing = list(pd.read_csv(path, nrows=0).columns)
    if existing != list(data.columns):
        raise ValueError(
            "Columns mismatch for {}: existing {}, got {}".format(
                path, existing, list(data.columns))
        )
    data.to_csv(path, index=False, header=False, mode="a")
