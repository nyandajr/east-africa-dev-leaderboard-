"""Shared constants for the East Africa Dev Leaderboard."""

from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / "data"
LEADERBOARD_FILE = DATA_DIR / "leaderboard.json"
HISTORY_FILE = DATA_DIR / "history.csv"
DASHBOARD_JSON = REPO_DIR / "docs" / "data.json"

# Countries tracked, each mapped to the location strings discover.py
# searches GitHub's Search API for -- the country name plus major cities,
# since some real candidates give only a city in their profile location
# field with no country name in it at all (confirmed case: av-dev2,
# location "dar es salaam").
COUNTRY_LOCATIONS = {
    "Tanzania": ["Tanzania", "Dar es Salaam", "Dodoma", "Arusha", "Mwanza", "Zanzibar"],
    "Kenya": ["Kenya", "Nairobi", "Mombasa", "Kisumu", "Nakuru"],
    "Uganda": ["Uganda", "Kampala", "Entebbe", "Mbarara", "Gulu"],
    "Rwanda": ["Rwanda", "Kigali", "Huye"],
    "Burundi": ["Burundi", "Bujumbura", "Gitega"],
}

# How many of a candidate's own (non-fork) repos get sampled for the
# classifier pass. More repos = better signal but more API calls per user.
REPOS_TO_SAMPLE_PER_USER = 5

# Commits sampled per repo when checking timing/message patterns.
COMMITS_TO_SAMPLE_PER_REPO = 30

# How many developers get published per country after ranking -- the
# board is a "top N", not a full dump of every candidate discover.py finds.
BOARD_SIZE_PER_COUNTRY = 20

UPDATE_CADENCE_DAYS = 5
