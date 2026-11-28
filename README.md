# YouTube Indonesia Trending Data

[![GitHub Super-Linter](https://github.com/syahrulhamdani/ytid-trends/workflows/Lint%20Code%20Base/badge.svg)](https://github.com/marketplace/actions/super-linter)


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
uv run python main.py      # retrieve trending videos into DATADIR
```

## Data Description

Full column documentation is coming soon.

Deprecated columns: `dislike` and `favorite` are kept so the CSV schema stays
stable, but they carry no data. YouTube removed public dislike counts in
Dec 2021 (`dislike` is empty) and `favoriteCount` is always 0 (`favorite`).
