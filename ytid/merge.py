"""Build the published ``trending.csv`` from the baseline and daily snapshots."""
import csv
import shutil
import sys
from pathlib import Path
from typing import List

from ytid.exceptions import StorageError

csv.field_size_limit(sys.maxsize)


def count_rows(path: Path) -> int:
    """Count data rows, respecting quoted multi-line values."""
    with open(path, newline="", encoding="utf-8") as file:
        return sum(1 for _ in csv.reader(file)) - 1


def merge_csv(baseline: Path, snapshots: List[Path], dest: Path) -> None:
    """Append the snapshots to the baseline without rewriting any value.

    Args:
        baseline: history published before the daily workflow existed.
        snapshots: retrieval CSVs, in the order to append them.
        dest: path of the merged CSV.

    Raises:
        StorageError: if a snapshot's header differs from the baseline's.
    """
    with open(baseline, "rb") as file:
        header = file.readline().rstrip(b"\r\n")

    shutil.copyfile(baseline, dest)
    with open(dest, "rb+") as merged:
        _end_with_newline(merged)
        for snapshot in snapshots:
            with open(snapshot, "rb") as file:
                if file.readline().rstrip(b"\r\n") != header:
                    raise StorageError(
                        f"Columns of {snapshot.name} differ from the baseline"
                    )
                shutil.copyfileobj(file, merged)
            _end_with_newline(merged)


def _end_with_newline(file) -> None:
    file.seek(-1, 2)
    last = file.read(1)
    file.seek(0, 2)
    if last != b"\n":
        file.write(b"\n")
