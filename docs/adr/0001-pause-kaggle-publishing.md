# Pause Kaggle publishing and do not collect comments

Status: accepted (interim, 2027-01-01). To be revisited when YouTube answers (#41).

We keep collecting snapshots into GCS, stop publishing to Kaggle, and ask
YouTube how its policies apply to this dataset. We also do not collect comments
(#3). Both rest on our reading of the
[YouTube API Developer Policies](https://developers.google.com/youtube/terms/developer-policies),
which is not legal advice:

- III.E.4.b and III.E.4.d: data fetched with an API key, including statistics,
  is deleted or refreshed within 30 days.
- III.G.1.a: API data is not redistributed.

## Considered options

- **Keep publishing daily:** adds new redistribution while the question is open.
- **Stop collecting and remove what we hold:** missed and deleted history cannot
  be collected again.
- **Refresh stored data every 30 days:** overwrites the values observed at
  trending time, which are what the dataset records.

## Consequences

- This does not make the project compliant. GCS keeps data past 30 days, and
  the Kaggle versions already published stay public.
- Publishing is off unless the repository variable `KAGGLE_PUBLISH` is `true`.
  The next version is then rebuilt from the baseline and every snapshot in GCS,
  so the pause leaves no gap.
