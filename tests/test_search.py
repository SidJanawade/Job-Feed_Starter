from jobfeed.feed import load, search, fresher_feed, is_fresher, dedupe
from jobfeed.api import app

JOBS = load()


def test_search_default_is_fresher_only_and_newest_first():
    r = search(JOBS)
    assert r and all(is_fresher(j) for j in r)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)


def test_city_filter_uses_aliases_and_ignores_case():
    a, b, c = search(JOBS, city="bangalore"), search(JOBS, city="Bengaluru"), search(JOBS, city="BENGALURU")
    assert a == b == c and a
    assert all(j["city"] == "Bengaluru" for j in a)
    assert all(j["city"] == "Mumbai" for j in search(JOBS, city="navi mumbai"))


def test_role_contains_is_case_insensitive_substring():
    r = search(JOBS, role_contains="ANALYST")
    assert r and all("analyst" in j["title"].lower() for j in r)


def test_fresher_only_false_includes_experienced_posts():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))


def test_no_duplicates_in_output():
    r = search(JOBS, fresher_only=False)
    assert len(dedupe(r)) == len(r)


def test_senior_duplicate_does_not_hide_fresher_post():
    senior = {"company": "X", "title": "Designer", "city": "pune", "experience": "2+ years", "posted_on": "2026-11-01"}
    fresher = dict(senior, experience="Fresher", city="Pune")
    assert fresher_feed([senior, fresher]) == [dict(fresher, city="Pune")]


def test_endpoint():
    c = app.test_client()
    r = c.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert data and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
    assert [j["posted_on"] for j in data] == sorted((j["posted_on"] for j in data), reverse=True)
    assert len(c.get("/jobs?fresher_only=false").get_json()) > len(c.get("/jobs").get_json())
    assert c.get("/jobs?city=Atlantis").get_json() == []
