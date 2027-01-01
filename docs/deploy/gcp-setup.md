# GCP and GitHub setup for the daily workflow

One-time setup for `.github/workflows/daily.yml`. Run as a project owner.
The workflow authenticates with Workload Identity Federation (no JSON keys).

```bash
export PROJECT_ID=<project-id>
export PROJECT_NUMBER=<PROJECT_NUMBER>   # gcloud projects describe $PROJECT_ID --format='value(projectNumber)'
export REPO=syahrulhamdani/ytid-trends
export SA=ytid-trends-ci
export POOL=github
export PROVIDER=ytid-trends
```

## 1. Enable APIs

```bash
gcloud services enable iam.googleapis.com iamcredentials.googleapis.com \
  sts.googleapis.com storage.googleapis.com --project $PROJECT_ID
```

## 2. Bucket, service account and roles

Create the bucket yourself and grant the account roles on that bucket only:
`objectAdmin` to read and write objects, `legacyBucketReader` for the
workflow's bucket existence check (`storage.buckets.get`).

```bash
export BUCKET=gs://indonesias-trending-youtube-video-statistics
export MEMBER=serviceAccount:$SA@$PROJECT_ID.iam.gserviceaccount.com

gcloud storage buckets create $BUCKET --project $PROJECT_ID \
  --location asia-southeast2 --uniform-bucket-level-access

gcloud iam service-accounts create $SA --project $PROJECT_ID \
  --display-name "ytid-trends GitHub Actions"

for role in roles/storage.objectAdmin roles/storage.legacyBucketReader; do
  gcloud storage buckets add-iam-policy-binding $BUCKET \
    --member $MEMBER --role $role
done
```

## 3. Workload Identity pool and provider (restricted to the repo's main branch)

```bash
gcloud iam workload-identity-pools create $POOL --project $PROJECT_ID \
  --location global --display-name "GitHub"

gcloud iam workload-identity-pools providers create-oidc $PROVIDER \
  --project $PROJECT_ID --location global --workload-identity-pool $POOL \
  --issuer-uri "https://token.actions.githubusercontent.com" \
  --attribute-mapping "google.subject=assertion.sub,attribute.repository=assertion.repository" \
  --attribute-condition "assertion.repository == '$REPO' && assertion.ref == 'refs/heads/main'"
```

## 4. Let the repo impersonate the service account

```bash
gcloud iam service-accounts add-iam-policy-binding \
  $SA@$PROJECT_ID.iam.gserviceaccount.com --project $PROJECT_ID \
  --role roles/iam.workloadIdentityUser \
  --member "principalSet://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/$POOL/attribute.repository/$REPO"
```

If the provider already exists, apply the same condition with
`gcloud iam workload-identity-pools providers update-oidc $PROVIDER`
(same `--project`, `--location`, `--workload-identity-pool` flags).

## 5. GitHub secrets and variables

Repository settings, Secrets and variables, Actions.

| Kind | Name | Value |
| --- | --- | --- |
| Secret | `API_KEY` | YouTube Data API key |
| Secret | `KAGGLE_API_TOKEN` | API token from your Kaggle account settings |
| Variable | `GCP_WORKLOAD_IDENTITY_PROVIDER` | `projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/github/providers/ytid-trends` |
| Variable | `GCP_SERVICE_ACCOUNT` | `ytid-trends-ci@<project-id>.iam.gserviceaccount.com` |

The GCP project comes from the credentials. Optional overrides (as env or
variables you wire in): `GCS_PROJECT`,
`GCS_BUCKET` (default `indonesias-trending-youtube-video-statistics`),
`GCS_LOCATION` (default `asia-southeast2`).

## 6. Seed the baseline (once, before the first run)

The history published before this workflow lives only on Kaggle. Copy it to
the bucket; the Kaggle job refuses to publish without it.

```bash
mkdir seed && cd seed
KAGGLE=https://www.kaggle.com/api/v1/datasets/download/syahrulhamdani/indonesias-trending-youtube-video-statistics
curl -L -o trending.zip $KAGGLE/trending.csv && unzip trending.zip
curl -L -o category.json $KAGGLE/category.json
gcloud storage cp trending.csv category.json $BUCKET/baseline/
```

## Operation

- The `kaggle` job is skipped unless the repository variable `KAGGLE_PUBLISH`
  is `true` (see [the decision record](../adr/0001-pause-kaggle-publishing.md)).
- Trigger manually: Actions, "Daily retrieval", Run workflow.
- The `retrieve` job uploads to `gs://<bucket>/trending/dt=YYYY-MM-DD/`.
  The `kaggle` job runs after it and cannot affect it; if Kaggle fails, re-run
  that job.
- The `kaggle` job publishes `trending.csv` (baseline plus every snapshot) and
  `category.json`.
- `gs://<bucket>/ledger/ledger.json` lists each file sent to Kaggle (rows,
  checksum, size) and the last version sent (`pending`) and confirmed
  (`published`). Kaggle processes uploads with a delay, so a version is
  confirmed by the following run.
- The job stops without publishing if a recorded file is missing or changed in
  GCS, or if Kaggle's `trending.csv` is not a version the ledger knows about
  (for example after a manual upload). For a deliberate manual upload, copy the
  new file to `baseline/trending.csv` and delete `ledger/ledger.json`; snapshots
  already contained in it must be moved out of `trending/` first.
