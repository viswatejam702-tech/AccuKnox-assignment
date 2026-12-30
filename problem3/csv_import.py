"""Problem 3: Import validated user records from CSV into SQLite."""

from __future__ import annotations

import argparse
import csv
import logging
import sqlite3
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from problem1.database import DEFAULT_DB_PATH, get_connection, init_database
from problem3.validators import normalize_and_validate_email, validate_name

DEFAULT_CSV_PATH = REPO_ROOT / "sample_data" / "users.csv"
REQUIRED_HEADERS = {"name", "email"}

logger = logging.getLogger(__name__)


def import_users_from_csv(
    csv_path: Path = DEFAULT_CSV_PATH,
    db_path: Path = DEFAULT_DB_PATH,
) -> dict[str, int]:
    """Read users from CSV, validate each row, and insert into SQLite safely."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    init_database(db_path)

    summary = {
        "total": 0,
        "imported": 0,
        "duplicates": 0,
        "invalid": 0,
        "failed": 0,
    }

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty or missing header row.")

        headers = {h.strip().lower() for h in reader.fieldnames if h}
        missing = REQUIRED_HEADERS - headers
        if missing:
            raise ValueError(f"CSV is missing required header(s): {', '.join(sorted(missing))}")

        insert_sql = "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)"
        with get_connection(db_path) as conn:
            for row_num, row in enumerate(reader, start=2):
                summary["total"] += 1
                try:
                    name = validate_name(row.get("name"))
                    email = normalize_and_validate_email(row.get("email"))
                    if name is None or email is None:
                        summary["invalid"] += 1
                        logger.warning("Row %d skipped (invalid name or email): %r", row_num, row)
                        continue

                    cursor = conn.execute(insert_sql, (name, email))
                    if cursor.rowcount == 1:
                        summary["imported"] += 1
                    else:
                        summary["duplicates"] += 1
                except sqlite3.Error as exc:
                    summary["failed"] += 1
                    logger.error("Row %d failed database insert: %s", row_num, exc)

    return summary


def format_summary(summary: dict[str, int]) -> str:
    """Format the CSV import summary for terminal output."""
    return "\n".join(
        [
            "=== CSV Import Summary ===",
            f"Total records        : {summary['total']}",
            f"Successfully imported: {summary['imported']}",
            f"Duplicate records    : {summary['duplicates']}",
            f"Invalid records      : {summary['invalid']}",
            f"Failed records       : {summary['failed']}",
        ]
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Import users from a CSV file into SQLite.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV_PATH, help="Path to users CSV file.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="Path to SQLite database.")
    args = parser.parse_args()

    summary = import_users_from_csv(csv_path=args.csv, db_path=args.db)
    print(format_summary(summary))


if __name__ == "__main__":
    main()
