# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && python -m pytest -q` (all pass). See `ISSUE.md` for the original task and `NOTES.md` for what changed.

## Run the API
```
pip install -r requirements.txt
flask --app jobfeed.api run
curl "localhost:5000/jobs?city=Pune&q=analyst"      # fresher only, newest first
curl "localhost:5000/jobs?fresher_only=false"       # everything, still cleaned and deduped
```
Deploy (Render/Railway): start command `gunicorn jobfeed.api:app` (see `Procfile`).

### More endpoints
```
curl "localhost:5000/jobs?city=Pune&since=7&limit=10&offset=0"   # last 7 days of data, page of 10 (total in X-Total-Count)
curl "localhost:5000/cities"                                      # fresher posts per city
curl "localhost:5000/audit"                                       # what the cleaning fixed, in numbers
curl "localhost:5000/feed.xml?city=Pune&q=analyst"                # Atom feed, subscribe in any reader
```
