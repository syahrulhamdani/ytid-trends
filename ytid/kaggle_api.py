"""Read-only view of the Kaggle dataset.

Requests are authenticated: anonymous listings can lag behind the latest
version.
"""
from typing import Dict

import requests
from requests.exceptions import RequestException

from ytid.exceptions import StorageError

LIST_URL = "https://www.kaggle.com/api/v1/datasets/list/{}"


def file_sizes(dataset_id: str, token: str) -> Dict[str, int]:
    """Return the size in bytes of each file in the latest dataset version.

    Args:
        dataset_id: ``<owner>/<slug>`` of the dataset.
        token: Kaggle API token.

    Raises:
        StorageError: if the token is empty or the files cannot be listed.
    """
    if not token:
        raise StorageError("KAGGLE_API_TOKEN must be set to list Kaggle files")
    try:
        response = requests.get(
            LIST_URL.format(dataset_id),
            headers={"Authorization": f"Bearer {token}"},
            timeout=60,
        )
        response.raise_for_status()
        files = response.json()["datasetFiles"]
        return {file["name"]: file["totalBytes"] for file in files}
    except (RequestException, ValueError, KeyError) as exc:
        raise StorageError(f"Cannot list Kaggle files: {exc}") from exc
