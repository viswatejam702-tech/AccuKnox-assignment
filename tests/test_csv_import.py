"""Offline unit tests for Problem 3 (CSV user import into SQLite)."""

from __future__ import annotations

from pathlib import Path

import pytest

from problem3.csv_import import import_users_from_csv


def test_csv_import_handles_duplicates_and_invalid_rows(tmp_path: Path) -> None:
    csv_file = tmp_path / "users.csv"
    csv_file.write_text(
        "name,email\n"
        "Viswa,VISWA@EXAMPLE.COM\n"
        "Viswa Dup,viswa@example.com\n"
        "Bad Email,not-an-email\n"
        ",empty-name@example.com\n"
        "Alex,alex@example.com\n",
        encoding="utf-8",
    )
    db_path = tmp_path / "users_test.db"
    summary = import_users_from_csv(csv_path=csv_file, db_path=db_path)
    assert summary["total"] == 5
    assert summary["imported"] == 2
    assert summary["duplicates"] == 1
    assert summary["invalid"] == 2
    assert summary["failed"] == 0


def test_csv_missing_headers_raises(tmp_path: Path) -> None:
    csv_file = tmp_path / "bad.csv"
    csv_file.write_text("full_name,contact\nViswa,123\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing required header"):
        import_users_from_csv(csv_path=csv_file, db_path=tmp_path / "u.db")


def test_csv_empty_file_raises(tmp_path: Path) -> None:
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        import_users_from_csv(csv_path=csv_file, db_path=tmp_path / "u.db")
