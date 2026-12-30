"""SQLite database helpers for Problem 1 (books storage)."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = REPO_ROOT / "database" / "accuknox.db"
SCHEMA_PATH = REPO_ROOT / "database" / "schema.sql"


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a SQLite connection with row access by column name."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_database(db_path: Path = DEFAULT_DB_PATH, schema_path: Path = SCHEMA_PATH) -> None:
    """Create database tables using the repository schema file."""
    schema_sql = schema_path.read_text(encoding="utf-8")
    with get_connection(db_path) as conn:
        conn.executescript(schema_sql)
    logger.info("Initialized SQLite database at %s", db_path)


def save_books(books: list[dict[str, Any]], db_path: Path = DEFAULT_DB_PATH) -> tuple[int, int]:
    """
    Insert validated book records inside a single transaction.

    Returns (inserted_count, duplicate_count).
    """
    inserted = 0
    duplicates = 0
    sql = """
        INSERT OR IGNORE INTO books (source_id, title, author, publication_year)
        VALUES (?, ?, ?, ?)
    """
    with get_connection(db_path) as conn:
        for book in books:
            cursor = conn.execute(
                sql,
                (
                    book["source_id"],
                    book["title"],
                    book["author"],
                    book.get("publication_year"),
                ),
            )
            if cursor.rowcount == 1:
                inserted += 1
            else:
                duplicates += 1
    return inserted, duplicates


def fetch_all_books(db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    """Return all stored books ordered by insertion order."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT book_id, source_id, title, author, publication_year, created_at
            FROM books
            ORDER BY book_id ASC
            """
        ).fetchall()
    return [dict(row) for row in rows]
