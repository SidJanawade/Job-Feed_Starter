"""Run: flask --app jobfeed.api run
GET /jobs?city=&q=&fresher_only=&since=&limit=&offset=   JSON list, newest first (total in X-Total-Count header)
GET /cities   fresher post count per city      GET /audit   what the cleaning fixed      GET /feed.xml   Atom feed (same filters)
"""
from flask import Flask, Response, jsonify, request
from .feed import load, search
from .extras import audit, atom_feed, city_counts, posted_within

app = Flask(__name__)
JOBS = load()  # 325 posts, loaded once at startup


class BadParam(Exception):
    pass


@app.errorhandler(BadParam)
def bad_param(err):
    return jsonify(error=str(err)), 400


@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"  # read-only fake data, safe for any frontend
    resp.headers["Access-Control-Expose-Headers"] = "X-Total-Count"
    return resp


def int_arg(name, default, lo, hi):
    raw = request.args.get(name)
    if raw is None or raw == "":
        return default
    try:
        n = int(raw)
    except ValueError:
        raise BadParam(f"{name} must be a whole number")
    if not lo <= n <= hi:
        raise BadParam(f"{name} must be between {lo} and {hi}")
    return n


def filtered():
    """Shared by /jobs and /feed.xml so both always agree."""
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in ("false", "0", "no")
    rows = search(JOBS, city=request.args.get("city"), role_contains=request.args.get("q"), fresher_only=fresher_only)
    since = int_arg("since", None, 0, 3650)
    if since is not None:
        rows = posted_within(rows, since, as_of=max(j["posted_on"] for j in JOBS))
    return rows


@app.get("/")
def index():
    return jsonify(service="job-feed", try_it="/jobs?city=Pune&q=analyst",
                   endpoints=["/jobs", "/cities", "/audit", "/feed.xml"])


@app.get("/jobs")
def jobs():
    rows = filtered()
    limit = int_arg("limit", len(rows) or 1, 1, 1000)
    offset = int_arg("offset", 0, 0, 10**6)
    resp = jsonify(rows[offset:offset + limit])
    resp.headers["X-Total-Count"] = str(len(rows))
    return resp


@app.get("/cities")
def cities():
    return jsonify(city_counts(JOBS))


@app.get("/audit")
def audit_view():
    return jsonify(audit(JOBS))


@app.get("/feed.xml")
def feed_xml():
    where = " ".join(x for x in (request.args.get("city"), request.args.get("q")) if x)
    xml = atom_feed(filtered(), f"Fresher jobs{' - ' + where if where else ''}", request.url)
    return Response(xml, mimetype="application/atom+xml")
