"""Problem 1: Fetch books from the Open Library Search API and store them in SQLite."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Any

import requests

# Allow running directly as: python problem1/books_api.py
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from problem1.database import DEFAULT_DB_PATH, fetch_all_books, init_database, save_books

OPEN_LIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"
DEFAULT_TIMEOUT_SECONDS = 10

logger = logging.getLogger(__name__)


def fetch_books_from_api(
    query: str,
    limit: int = 10,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> list[dict[str, Any]]:
    """Fetch and validate book records from the Open Library Search API."""
    if not query.strip():
        raise ValueError("Search query cannot be empty.")
    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    try:
        response = requests.get(
            OPEN_LIBRARY_SEARCH_URL,
            params={"q": query.strip(), "limit": limit},
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.Timeout as exc:
        raise RuntimeError(f"Open Library API timed out after {timeout}s.") from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Open Library API request failed: {exc}") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError("Open Library API returned malformed JSON.") from exc

    if not isinstance(payload, dict) or not isinstance(payload.get("docs"), list):
        raise RuntimeError("Unexpected Open Library response structure: missing 'docs' list.")

    books: list[dict[str, Any]] = []
    for doc in payload["docs"]:
        if not isinstance(doc, dict):
            continue
        source_id = str(doc.get("key") or "").strip()
        title = str(doc.get("title") or "").strip()
        if not source_id or not title:
            logger.warning("Skipping book record missing required key or title: %r", doc)
            continue

        authors = doc.get("author_name")
        if isinstance(authors, list) and authors:
            author = ", ".join(str(name).strip() for name in authors if str(name).strip())
        else:
            author = "Unknown Author"

        raw_year = doc.get("first_publish_year")
        publication_year: int | None = None
        if isinstance(raw_year, int) and not isinstance(raw_year, bool):
            publication_year = raw_year

        books.append(
            {
                "source_id": source_id,
                "title": title,
                "author": author or "Unknown Author",
                "publication_year": publication_year,
            }
        )
    return books


def format_books_table(books: list[dict[str, Any]]) -> str:
    """Format stored book records into a clean terminal table."""
    if not books:
        return "No books found in database."

    headers = ["ID", "Source ID", "Title", "Author", "Year"]
    rows = [
        [
            str(b["book_id"]),
            str(b["source_id"])[:22],
            str(b["title"])[:38],
            str(b["author"])[:28],
            "N/A" if b["publication_year"] is None else str(b["publication_year"]),
        ]
        for b in books
    ]
    widths = [max(len(headers[i]), *(len(r[i]) for r in rows)) for i in range(len(headers))]

    def fmt_row(cols: list[str]) -> str:
        return " | ".join(cols[i].ljust(widths[i]) for i in range(len(headers)))

    separator = "-+-".join("-" * w for w in widths)
    lines = [fmt_row(headers), separator, *(fmt_row(r) for r in rows)]
    return "\n".join(lines)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Fetch books from Open Library and store in SQLite.")
    parser.add_argument("--query", default="python programming", help="Search query for Open Library.")
    parser.add_argument("--limit", type=int, default=10, help="Maximum number of records to fetch.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="Path to SQLite database.")
    args = parser.parse_args()

    init_database(args.db)
    books = fetch_books_from_api(query=args.query, limit=args.limit)
    inserted, duplicates = save_books(books, db_path=args.db)
    logger.info("Fetched=%d Inserted=%d Duplicates=%d", len(books), inserted, duplicates)

    stored = fetch_all_books(db_path=args.db)
    print(format_books_table(stored))


if __name__ == "__main__":
    main()
