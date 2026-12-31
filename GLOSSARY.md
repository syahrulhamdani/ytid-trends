# YouTube Indonesia Trending

Daily snapshots of YouTube's trending videos in Indonesia, published as a dataset so anyone can analyse what trends over time.

## Language

**Trending video**:
A video on YouTube's most-popular chart for Indonesia at the moment of retrieval.
_Avoid_: Popular video, hot video

**Retrieval**:
One run that collects every trending video at that moment.
_Avoid_: Scrape, crawl, fetch

**Snapshot**:
One video's metadata and statistics as observed during one retrieval. The same video yields a new snapshot at each retrieval it appears in.
_Avoid_: Row, record, entry

**Trending time**:
The UTC moment a retrieval happened, shared by all of its snapshots.
_Avoid_: Retrieved at, crawl time, timestamp

**Publish time**:
The moment the creator published the video, independent of when it trended.
_Avoid_: Upload time, created time

**Dataset**:
The accumulated snapshots across all retrievals, published on Kaggle.
_Avoid_: Database, dump

**Dataset version**:
A Jakarta-time stamp that identifies one retrieval's output within the dataset.
_Avoid_: Run id, batch id

**Baseline**:
The part of the dataset published before the daily workflow existed.
_Avoid_: Seed, backup

**Ledger**:
The record of which files were sent to Kaggle and which version is live there.
_Avoid_: Log, manifest

**Deprecated statistic**:
A statistic the dataset keeps for schema compatibility but that YouTube no longer provides: dislike and favorite counts.
_Avoid_: Legacy field, null column
