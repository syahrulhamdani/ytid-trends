"""Module consists of necessary configurations."""
import os

LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")

API_KEY = os.getenv("API_KEY", "")
URL = os.getenv("URL", "")
DATADIR = os.getenv("DATADIR", "data")

# Optional GCS system of record. Uploading is off unless GCS_UPLOAD is truthy,
# so the plain local-CSV behaviour of main.py is unchanged by default.
GCS_UPLOAD = os.getenv("GCS_UPLOAD", "").strip().lower() in {"1", "true", "yes"}
GCS_PROJECT = os.getenv("GCS_PROJECT", "")
GCS_BUCKET = os.getenv("GCS_BUCKET", "indonesias-trending-youtube-video-statistics")
GCS_LOCATION = os.getenv("GCS_LOCATION", "asia-southeast2")

KAGGLE_API_TOKEN = os.getenv("KAGGLE_API_TOKEN", "")
KAGGLE_DATASET = os.getenv(
    "KAGGLE_DATASET", "syahrulhamdani/indonesias-trending-youtube-video-statistics"
)
