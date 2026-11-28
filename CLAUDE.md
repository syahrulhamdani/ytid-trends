# ytid-trends

Daily YouTube Indonesia trending-video statistics for a Kaggle dataset. See `README.md` for setup.

- Checks: `uv run pytest` and `uvx ruff check --select E,F .` (what CI runs). Mock the YouTube API in tests; never call it.
- The CSV column set and order are a contract with the published dataset. Changing them needs the maintainer's say-so.
- The layout is flat (`common/`, `ytid/`), not the `<project>/core|services|repository` structure in the global guidance. `origin/ref-restructure-modules` is a stale attempt at that move.
- Commits and PRs follow conventional commits. Each PR closes its issue.

## Agent skills

### Issue tracker

Issues live in GitHub Issues (`gh` CLI). See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
