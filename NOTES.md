# NOTES
1. **Broke:** `min_years` read the LAST number ("0-2 yrs" -> 2), so 64 of 224 fresher posts were dropped. City aliases and `dedupe` were case-sensitive.
2. **Also broke (not in the tests):** `fresher_feed` deduped before filtering, so a "2+ years" duplicate could hide a fresher post. It now filters first.
3. **Changed:** `min_years` takes the first number. `normalize_city` and `dedupe` ignore case, spacing and city aliases. `load()` finds the data file from any folder.
4. **Added:** `search(jobs, city, role_contains, fresher_only)` and `GET /jobs?city=&q=` (Flask, plain JSON list, newest first).
5. **Extras (in `extras.py`, they never change what `search` returns):** `/jobs` also takes `since`, `limit`, `offset` (total in `X-Total-Count`), plus `/cities`, `/audit` (what cleaning fixed), `/feed.xml` (Atom feed).
6. **Threw away:** a `{count, jobs}` wrapper (brief says return JSON, so a plain list), fuzzy/typo search (would change what "contains" means), `utm_` stripping.
7. **Deployed:** https://job-feed-starter-pgkf.onrender.com (Render free tier, so the first request after idle can take ~30s). Tried only by hand, no load testing.
8. **Limits:** "same company + title + city" is my definition of a duplicate, so real postings with different URLs get merged. `since` counts back from the newest post in the data (2026-11-30), not today. Only 4 city aliases are known.
9. **AI use:** built with Claude. Prompts are in the form. `pytest -q`: 3 original + 13 new tests pass.
