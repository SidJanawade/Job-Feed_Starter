import xml.etree.ElementTree as ET
from jobfeed.feed import load, search, fresher_feed
from jobfeed.extras import audit, city_counts, posted_within, atom_feed
from jobfeed.api import app

JOBS = load()


def test_audit_numbers_add_up():
    a = audit(JOBS)
    assert a["raw_posts"] == 325
    assert a["fresher_posts_before_dedupe"] - a["duplicates_merged"] == a["final_fresher_feed"] == len(fresher_feed(JOBS))
    assert a["unreadable_experience"] == 0


def test_city_counts_match_search_and_use_clean_names():
    rows = city_counts(JOBS)
    assert sum(r["count"] for r in rows) == len(search(JOBS))
    assert "bangalore" not in {r["city"] for r in rows} and "Bengaluru" in {r["city"] for r in rows}
    assert [r["count"] for r in rows] == sorted((r["count"] for r in rows), reverse=True)


def test_posted_within_counts_back_from_newest_post():
    rows = search(JOBS)
    newest = rows[0]["posted_on"]
    assert all(j["posted_on"] == newest for j in posted_within(rows, 0))
    assert 0 < len(posted_within(rows, 7)) < len(rows)


def test_atom_feed_is_valid_xml_with_entries():
    root = ET.fromstring(atom_feed(search(JOBS, city="Pune"), "t", "http://x/feed.xml", limit=5))
    ns = "{http://www.w3.org/2005/Atom}"
    assert root.tag == ns + "feed" and len(root.findall(ns + "entry")) == 5


def test_api_pagination_total_header_and_errors():
    c = app.test_client()
    full = c.get("/jobs").get_json()
    r = c.get("/jobs?limit=5&offset=2")
    assert r.get_json() == full[2:7] and int(r.headers["X-Total-Count"]) == len(full)
    assert c.get("/jobs?limit=abc").status_code == 400
    assert c.get("/jobs?limit=0").status_code == 400
    assert c.get("/jobs?since=-1").status_code == 400
    assert len(c.get("/jobs?since=3").get_json()) <= len(full)


def test_api_new_endpoints():
    c = app.test_client()
    assert c.get("/cities").get_json()[0]["count"] > 0
    assert c.get("/audit").get_json()["raw_posts"] == 325
    r = c.get("/feed.xml?city=Pune&q=analyst")
    assert r.status_code == 200 and "atom+xml" in r.content_type
    assert len(ET.fromstring(r.data).findall("{http://www.w3.org/2005/Atom}entry")) == len(c.get("/jobs?city=Pune&q=analyst").get_json())
    assert c.get("/jobs").headers["Access-Control-Allow-Origin"] == "*"
