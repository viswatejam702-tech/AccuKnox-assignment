# Assumptions & Limitations

1. **Problem 1 (Open Library API):**
   - Uses the public `https://openlibrary.org/search.json` endpoint with a 10-second timeout.
   - `source_id` uses Open Library's `key` (e.g., `/works/OL...W`) with a `UNIQUE` constraint to prevent duplicate records via `INSERT OR IGNORE`.
   - `publication_year` is nullable because some API records omit `first_publish_year`.
   - Missing author lists default to `"Unknown Author"`.

2. **Problem 2 (Student Scores API & Visualization):**
   - No external student-score API was specified, so `problem2/student_scores_api.py` provides a reproducible local FastAPI endpoint at `GET /students`.
   - Missing (`None`), boolean, non-numeric, `NaN`/`Inf`, and out-of-range (`< 0` or `> 100`) scores are **skipped and counted**, never silently replaced with `0`.
   - Students with zero valid scores remain visible in the console table with `average_score = NaN` and `status = no_valid_scores`, and are excluded from the bar chart and overall average.

3. **Problem 3 (CSV Import into SQLite):**
   - Required headers: `name`, `email` (case-insensitive header check).
   - Emails are stripped and normalized to lowercase before validation and insertion.
   - Duplicate emails are prevented by SQLite `UNIQUE` constraint + `INSERT OR IGNORE`, counted in `Duplicate records` without crashing the import.
   - Invalid rows are logged and skipped without aborting valid rows.

4. **Tests:**
   - All pytest suites run offline with mocked HTTP calls (`unittest.mock.patch`), requiring no live internet or paid API keys.

5. **Python Version:**
   - Written with Python 3.11+ compatible syntax (`from __future__ import annotations`, `X | None` typing) and runs cleanly on Python 3.10+.
