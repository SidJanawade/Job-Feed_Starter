"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

# keys are lower-case: lookups are done on city.lower()
CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path=None):
    # Default is resolved from this file, not the cwd, so it works from anywhere.
    with open(path or DEFAULT_PATH) as f:
        return json.load(f)


def normalize_city(city):
    c = " ".join((city or "").split())  # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # first number is the lower bound: "0-2 yrs" -> 0, "1-3 years" -> 1, "5+ years" -> 5
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _norm_text(s):
    return " ".join((s or "").split()).casefold()


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case/spacing/city aliases).
    Keeps the first one seen."""
    seen, out = set(), []
    for j in jobs:
        k = (_norm_text(j.get("company")), _norm_text(j.get("title")), normalize_city(j.get("city")).casefold())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    # Filter BEFORE deduping: otherwise a non-fresher duplicate listed first can hide a fresher post.
    freshers = [j for j in jobs if is_fresher(j)]
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(freshers)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, filter and search jobs. Returns a list sorted newest first.

    city: matched after normalisation, so 'bangalore', 'Bengaluru' and 'BENGALURU' all work.
    role_contains: case-insensitive substring of the job title.
    fresher_only: keep only fresher posts (default). False returns all posts, still cleaned and deduped.
    """
    pool = [j for j in jobs if is_fresher(j)] if fresher_only else list(jobs)
    out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(pool)]
    if city and city.strip():
        want = normalize_city(city).casefold()
        out = [j for j in out if j["city"].casefold() == want]
    if role_contains and role_contains.strip():
        needle = _norm_text(role_contains)
        out = [j for j in out if needle in _norm_text(j.get("title"))]
    # ISO dates sort correctly as strings; reverse sort is stable so ties keep file order.
    return sorted(out, key=lambda j: j.get("posted_on", ""), reverse=True)
