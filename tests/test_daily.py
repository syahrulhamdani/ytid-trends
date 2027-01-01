"""Tests for the daily entry point: GCS is optional and mocked."""
from pathlib import Path
from unittest.mock import patch

import daily


def test_local_only_when_gcs_not_configured():
    with patch.object(daily.main_module, "main",
                      return_value=Path("data/f.csv")) as m, \
         patch.object(daily.config, "GCS_UPLOAD", False), \
         patch.object(daily.storage, "publish") as pub:
        daily.run()
    m.assert_called_once()
    pub.assert_not_called()


def test_uploads_when_configured():
    f = Path("data/trending_20260102.0000.csv")
    with patch.object(daily.main_module, "main", return_value=f), \
         patch.object(daily.config, "GCS_UPLOAD", True), \
         patch.object(daily.storage, "client", return_value="C"), \
         patch.object(daily.storage, "publish") as pub:
        daily.run()
    pub.assert_called_once_with("C", daily.config.GCS_BUCKET,
                                daily.config.GCS_LOCATION, f.as_posix())
