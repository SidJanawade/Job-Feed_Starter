"""Extra features built ON TOP of feed.py. They never change what search()/fresher_feed() return."""
from collections import Counter
from datetime import date, timedelta
import xml.etree.ElementTree as ET

from .feed import is_fresher, min_years, normalize_city, fresher_feed, search


def newest_date(jobs):
    """ISO date of the newest post, or None. Used as 'today' because the data is a frozen snapshot."""
    dates = [j["posted_on"] for j in jobs if j.get("posted_on")]
    return max(dates) if dates else None


def posted_within(jobs, days, as_of=None):
    """Keep posts from the last `days` days, counted back from `as_of` (default: newest post in `jobs`)."""
    as_of = as_of or newest_date(jobs)
    if as_of is None:
        return []
    cutoff = (date.fromisoformat(as_of) - timedelta(days=days)).isoformat()
    return [j for j in jobs if j.get("posted_on", "") >= cutoff]


def city_counts(jobs, fresher_only=True):
    """[{'city': 'Pune', 'count': 41}, ...] biggest first, ties alphabetical."""
    rows = search(jobs, fresher_only=fresher_only)
    counts = Counter(j["city"] for j in rows)
    return [{"city": c, "count": n} for c, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]


def audit(jobs):
    """What the cleaning did to the raw data, in numbers."""
    fresher_raw = [j for j in jobs if is_fresher(j)]
    final = fresher_feed(jobs)
    return {
        "raw_posts": len(jobs),
        "fresher_posts_before_dedupe": len(fresher_raw),
        "duplicates_merged": len(fresher_raw) - len(final),
        "final_fresher_feed": len(final),
        "city_spellings_fixed": sum(1 for j in jobs if normalize_city(j["city"]) != j["city"]),
        "unreadable_experience": sum(1 for j in jobs if min_years(j.get("experience")) is None),
        "newest_post": newest_date(jobs),
    }


def atom_feed(jobs, title, self_url, limit=50):
    """Atom 1.0 XML (bytes) for the first `limit` jobs. Subscribe in any feed reader."""
    ns = "http://www.w3.org/2005/Atom"
    ET.register_namespace("", ns)
    root = ET.Element(f"{{{ns}}}feed")
    ET.SubElement(root, f"{{{ns}}}title").text = title
    ET.SubElement(root, f"{{{ns}}}id").text = self_url
    ET.SubElement(root, f"{{{ns}}}link", rel="self", href=self_url)
    newest = newest_date(jobs)
    ET.SubElement(root, f"{{{ns}}}updated").text = f"{newest or '1970-01-01'}T00:00:00Z"
    for j in jobs[:limit]:
        e = ET.SubElement(root, f"{{{ns}}}entry")
        ET.SubElement(e, f"{{{ns}}}title").text = f"{j['title']} at {j['company']} ({j['city']})"
        ET.SubElement(e, f"{{{ns}}}id").text = f"urn:jobfeed:{j['id']}"
        ET.SubElement(e, f"{{{ns}}}link", href=j["url"])
        ET.SubElement(e, f"{{{ns}}}updated").text = f"{j['posted_on']}T00:00:00Z"
        ET.SubElement(e, f"{{{ns}}}summary").text = f"Experience: {j['experience']}"
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)
