# YouTube Indonesia Trending Data

[![CI](https://github.com/syahrulhamdani/ytid-trends/actions/workflows/ci.yml/badge.svg)](https://github.com/syahrulhamdani/ytid-trends/actions/workflows/ci.yml)


Extract YouTube Indonesia trending data.

## Motivation

Inspired by [datasnaek](https://www.kaggle.com/datasnaek/youtube-new) who provides trending YouTube video statistics, I decided
to create Indonesia trending YouTube video statistics which is generated daily.

The generated video statistics data will be live on Kaggle Dataset so everyone
can access and do what they want to do.

## Getting Started

This repository uses Python 3.12 and [uv](https://docs.astral.sh/uv/) to manage
the Python version and the virtual environment.

```bash
uv sync                    # create .venv and install dependencies
cp .env.example .env       # then set API_KEY (YouTube Data API key)
uv run --env-file .env python main.py   # retrieve trending videos into DATADIR
```

The application reads `API_KEY`, `URL`, `DATADIR` and `LOG_LEVEL` from
environment variables and does not load `.env` itself, so pass the file with
uv's `--env-file`. Use the same flag for other entry points, e.g.
`uv run --env-file .env python last_retrieved_trending.py`. Alternatively,
export the variables in your shell and run `uv run python main.py`.

## Daily workflow

A scheduled GitHub Actions workflow retrieves the trending videos daily,
stores them in GCS and publishes the dataset to Kaggle, keeping a ledger
that reconciles the two.
Kaggle publishing is currently paused, see
[the decision record](docs/adr/0001-pause-kaggle-publishing.md). One-time setup:
[docs/deploy/gcp-setup.md](docs/deploy/gcp-setup.md). Locally,
`GCS_UPLOAD=true uv run python daily.py` adds the GCS upload; without it,
`daily.py` behaves like `main.py`.

## Data Description

Full column documentation is coming soon.

Deprecated columns: `dislike` and `favorite` are kept so the CSV schema stays
stable, but they carry no data. YouTube removed public dislike counts in
Dec 2021 (`dislike` is empty) and `favoriteCount` is always 0 (`favorite`).
