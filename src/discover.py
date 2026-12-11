"""Phase A: candidate discovery, via GitHub's own Search API.

Previously sourced straight from committers.top's public
rank_only/<country>.json feed (see classify.py's docstring and the
README for why that was adopted -- it solved discovery at a scale this
project couldn't replicate with a naive GitHub Search API call).
Dropped on 2026-12-11 after committers.top started silently excluding
any account whose yearly contribution volume crosses an undisclosed
automation threshold -- an upstream editorial decision this board has
no visibility into, and one that had already removed this project's
own maintainer from consideration. There's no way to tell who else it's
silently dropping, which defeats the point of running an independent
leaderboard: it would just be re-publishing committers.top's own blind
spots under a different name.

Two problems the original naive GitHub-Search-only approach had, that
committers.top solved and this replacement now has to solve itself:

  1. GitHub's search index only exposes ~1,000 results per query
     (10 pages x 100), sorted by followers by default -- naively taking
     the top N by followers misses deep, low-follower/high-activity
     accounts. A live spot-check before switching to committers.top
     found 9 Tanzanian devs with 1,500-4,000+ contributions each who
     all ranked beyond followers-rank 100 (one as deep as rank 645, 11
     followers). Solved here by bucketing each query across
     followers:<a>..<b> ranges and paginating every bucket fully,
     instead of one followers-sorted top-N call -- this enumerates
     every matching account, not just the most-followed ones.
  2. Some real candidates have only a city in their location field, no
     country name at all (av-dev2: "dar es salaam", no "Tanzania").
     Solved by also querying each country's major cities and merging/
     deduping with the country-name query.
"""

import time

import requests

from config import COUNTRY_LOCATIONS

SEARCH_URL = "https://api.github.com/search/users"
PER_PAGE = 100
MAX_PAGES = 10  # GitHub's search index caps any single query at 1,000 results

# Floor of 7 followers, not 0 -- matches committers.top's own documented
# minimum (confirmed during the investigation into why this project
# switched away from it). Measured directly against location:"Tanzania":
# followers 0..0 alone matches 3,363 accounts, 1..1 matches 754 -- almost
# entirely dead/throwaway profiles whose location field happens to contain
# the word, not real developers (the lowest real candidate found in the
# original spot-check had 11 followers). Below 7 the noise swamps the
# signal and multiplies runtime for no benefit; from 7 followers up, fine
# buckets catch real deep candidates exactly like that one (7..9 alone
# measured at 218 matches -- tractable).
FOLLOWER_BUCKETS = [
    (7, 9), (10, 19), (20, 49),
    (50, 99), (100, 249), (250, 499), (500, 999),
    (1000, 2499), (2500, 4999), (5000, 9999), (10000, None),
]


def _search_page(query, page, token):
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    resp = requests.get(SEARCH_URL, params={"q": query, "per_page": PER_PAGE, "page": page},
                         headers=headers, timeout=30)
    if resp.status_code == 403:
        # Secondary rate limit -- back off once rather than silently
        # dropping this page's candidates.
        time.sleep(60)
        resp = requests.get(SEARCH_URL, params={"q": query, "per_page": PER_PAGE, "page": page},
                             headers=headers, timeout=30)
    resp.raise_for_status()
    time.sleep(2)  # stay well under the 30 req/min authenticated search limit
    return resp.json()


def _search_bucket(location, lo, hi, token):
    followers_q = f"{lo}..{hi}" if hi is not None else f">={lo}"
    query = f'location:"{location}" followers:{followers_q} type:user'
    logins = []
    page = 1
    while page <= MAX_PAGES:
        items = _search_page(query, page, token).get("items", [])
        logins.extend(item["login"] for item in items)
        if len(items) < PER_PAGE:
            return logins
        page += 1
    # Hit the 1,000-result ceiling on a bucket that was supposed to stay
    # under it -- split it further rather than silently truncating.
    if hi is None:
        mid = lo + 10000
        return _search_bucket(location, lo, mid, token) + _search_bucket(location, mid + 1, None, token)
    if hi > lo:
        mid = lo + (hi - lo) // 2
        return _search_bucket(location, lo, mid, token) + _search_bucket(location, mid + 1, hi, token)
    return logins  # lo == hi and still over 1,000 -- nothing finer to split into


def discover_country(country, token):
    """Returns every GitHub account findable via Search API across the
    country's name and its major cities, deduped.
    """
    seen = set()
    candidates = []
    for location in COUNTRY_LOCATIONS[country]:
        for lo, hi in FOLLOWER_BUCKETS:
            for login in _search_bucket(location, lo, hi, token):
                if login not in seen:
                    seen.add(login)
                    candidates.append({"login": login, "country": country})
    return candidates


def discover_all(token):
    all_candidates = {}
    for country in COUNTRY_LOCATIONS:
        found = discover_country(country, token)
        print(f"[discover] {country}: {len(found)} candidates")
        all_candidates[country] = found
    return all_candidates


if __name__ == "__main__":
    import os
    discover_all(os.environ["GITHUB_TOKEN"])
