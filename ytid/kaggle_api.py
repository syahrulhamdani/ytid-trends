"""Read-only view of the public Kaggle dataset."""
from typing import Dict

import requests
from requests.exceptions import RequestException

from ytid.exceptions import StorageError

LIST_URL = "https://www.kaggle.com/api/v1/datasets/list/{}"


def file_sizes(dataset_id: str) -> Dict[str, int]:
    """Return the size in bytes of each file in the latest dataset version.

    Args:
        dataset_id: ``<owner>/<slug>`` of a public dataset.

    Raises:
        StorageError: if the files cannot be listed.
    """
    try:
        response = requests.get(LIST_URL.format(dataset_id), timeout=60)
        response.raise_for_status()
        files = response.json()["datasetFiles"]
        return {file["name"]: file["totalBytes"] for file in files}
    except (RequestException, ValueError, KeyError) as exc:
        raise StorageError(f"Cannot list Kaggle files: {exc}") from exc
