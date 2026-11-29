# GCP and GitHub setup for the daily workflow

One-time setup for `.github/workflows/daily.yml`. Run as a project owner.
The workflow authenticates with Workload Identity Federation (no JSON keys).

```bash
export PROJECT_ID=dan-remote-coding-agents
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

## 2. Service account and roles

The workflow creates the bucket if missing and writes objects, so the account
needs bucket-create and object read/write. `roles/storage.admin` is the
simplest; to narrow it, create the bucket once yourself and grant only
`roles/storage.objectAdmin` on it.

```bash
gcloud iam service-accounts create $SA --project $PROJECT_ID \
  --display-name "ytid-trends GitHub Actions"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member "serviceAccount:$SA@$PROJECT_ID.iam.gserviceaccount.com" \
  --role roles/storage.admin
```

## 3. Workload Identity pool and provider (restricted to the repo)

```bash
gcloud iam workload-identity-pools create $POOL --project $PROJECT_ID \
  --location global --display-name "GitHub"

gcloud iam workload-identity-pools providers create-oidc $PROVIDER \
  --project $PROJECT_ID --location global --workload-identity-pool $POOL \
  --issuer-uri "https://token.actions.githubusercontent.com" \
  --attribute-mapping "google.subject=assertion.sub,attribute.repository=assertion.repository" \
  --attribute-condition "assertion.repository == '$REPO'"
```

## 4. Let the repo impersonate the service account

```bash
gcloud iam service-accounts add-iam-policy-binding \
  $SA@$PROJECT_ID.iam.gserviceaccount.com --project $PROJECT_ID \
  --role roles/iam.workloadIdentityUser \
  --member "principalSet://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/$POOL/attribute.repository/$REPO"
```

## 5. GitHub secrets and variables

Repository settings, Secrets and variables, Actions.

| Kind | Name | Value |
| --- | --- | --- |
| Secret | `API_KEY` | YouTube Data API key |
| Secret | `KAGGLE_USERNAME` | Kaggle username |
| Secret | `KAGGLE_KEY` | Kaggle API key |
| Variable | `GCP_WORKLOAD_IDENTITY_PROVIDER` | `projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/github/providers/ytid-trends` |
| Variable | `GCP_SERVICE_ACCOUNT` | `ytid-trends-ci@dan-remote-coding-agents.iam.gserviceaccount.com` |

Optional overrides (as env or variables you wire in): `GCS_PROJECT`,
`GCS_BUCKET` (default `indonesias-trending-youtube-video-statistics`),
`GCS_LOCATION` (default `asia-southeast2`).

## Operation

- Trigger manually: Actions, "Daily retrieval", Run workflow.
- The `retrieve` job uploads to `gs://<bucket>/trending/dt=YYYY-MM-DD/`.
  The `kaggle` job runs after it and cannot affect it; if Kaggle fails, re-run
  that job to re-sync from GCS.
- Because Kaggle's docs do not say whether a new version keeps files absent
  from the upload folder, the Kaggle job uploads the full history from GCS
  every time, which is correct under either behaviour.
