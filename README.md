# East Africa Dev Ledger

A real, GitHub-verified developer leaderboard for East Africa, refreshed
every 5 days directly from GitHub's own GraphQL API — built after
[committers.top](https://committers.top) was found stale for weeks at a
time and, worse, ranking farmed commit history as real activity.

**[Live dashboard](https://nyandajr.github.io/east-africa-dev-leaderboard-/)**

## Why this exists

committers.top ranked `ebrahimHakimuddin` #2 on Tanzania's leaderboard for a
repo whose own README claims it doesn't create real commits — it does:
~137,000 of them, messages literally reading "commit 5000," "commit 4999,"
all landing in the same second. Raw commit counts alone can't catch that,
and the scraper feeding the site had gone stale since 2026-09-02 with
nobody the wiser.

## How it works

**Discovery** (`src/discover.py`): candidates per country come straight
from GitHub's own Search API — not from committers.top. This project
originally shortlisted candidates from committers.top's public
`rank_only/<country>.json` feed, after an even earlier version (the top
40 per country by GitHub follower count) turned out to miss real,
highly active developers badly: a live spot-check against
committers.top/tanzania_public found 9 developers with 1,500-4,000+
contributions each who all ranked beyond followers-rank 100 (one as deep
as rank 645), plus a 10th whose location field doesn't contain the
country's name at all, so no location-text search would ever surface
them. committers.top's own GH Archive-based crawling solved both
problems at a scale this project couldn't replicate — until 2026-12-01,
when it started silently excluding any account whose yearly contribution
volume crosses an undisclosed threshold, on the theory that activity
that high is automation. That's an upstream editorial call this board
has no visibility into, and it had already removed this project's own
maintainer from committers.top's feed — with no way to tell who else it
was quietly dropping. Re-publishing someone else's blind spots under an
"independent" leaderboard defeats the point, so discovery was moved back
onto GitHub's own Search API on 2026-12-11, this time solving the two
original problems directly: querying each country's name *and* its major
cities (catches location fields with no country name in them), and
bucketing every query by follower-count range instead of taking a single
followers-sorted top-N (catches real candidates no matter how few
followers they have, since GitHub's search index only exposes ~1,000
results per unbucketed query).

**Classification** (`src/classify.py`, investigative tool, not applied to
the published board): samples a candidate's own (non-fork) repos and
labels their commit pattern as one of `FARMED` (generic/sequential
messages like "commit 5000" landing multiple-per-timestamp — how
`ebrahimHakimuddin`'s ~137k-commit repo was caught), `IMPORTED_HISTORY`
(real commits pushed all at once from history that predates the repo
itself), `AUTOMATED_PIPELINE` (regular intervals with real, content-aware
messages — legitimate cron-driven pipelines), or `ORGANIC`. This was
wired into the live ranking briefly (excluding `FARMED` accounts
outright) but reverted by request — the board counts everyone
`discover.py` finds, with `classify.py` available to run standalone for
anyone who wants the classification without it affecting who's ranked.

**Refresh** (`src/update_leaderboard.py`): for every candidate, pulls
their real
`contributionsCollection.contributionCalendar.totalContributions` (minus
GitHub's own `restrictedContributionsCount`, so private-repo activity
can't inflate a public ranking) from GitHub's GraphQL API, drops anyone
at 0, ranks the rest, and keeps the top 20 per country for
`docs/data.json`. Runs on the VM's own crontab every 5 days — not GitHub
Actions, same reasoning as every other tracker in this portfolio
(schedule triggers deliver a fraction of their configured cadence for
sub-hourly jobs; less of a concern at 5 days, but no reason to introduce
a second automation pattern for one repo).

## Data

- `docs/data.json` — current leaderboard snapshot per country, fetched by
  the dashboard.
- `data/history.csv` — append-only history of every refresh, for tracking
  movement over time. Rows before the 3-country expansion don't have a
  `country` column (Tanzania-only at the time).
