"""Offline unit tests for Problem 1 (Open Library books API + SQLite)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

from problem1.books_api import fetch_books_from_api
from problem1.database import fetch_all_books, init_database, save_books


def test_fetch_books_success() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {
        "docs": [
            {
                "key": "/works/OL1W",
                "title": "Fluent Python",
                "author_name": ["Luciano Ramalho"],
                "first_publish_year": 2015,
            }
        ]
    }
    with patch("problem1.books_api.requests.get", return_value=mock_resp):
        books = fetch_books_from_api("python", limit=1)
    assert len(books) == 1
    assert books[0]["source_id"] == "/works/OL1W"
    assert books[0]["author"] == "Luciano Ramalho"
    assert books[0]["publication_year"] == 2015


def test_fetch_books_timeout() -> None:
    with patch("problem1.books_api.requests.get", side_effect=requests.Timeout()):
        with pytest.raises(RuntimeError, match="timed out"):
            fetch_books_from_api("python")


def test_fetch_books_http_error() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status.side_effect = requests.HTTPError("500 Server Error")
    with patch("problem1.books_api.requests.get", return_value=mock_resp):
        with pytest.raises(RuntimeError, match="request failed"):
            fetch_books_from_api("python")


def test_fetch_books_missing_fields_skipped_and_year_nullable() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {
        "docs": [
            {"key": "", "title": "No Key Book"},
            {"key": "/works/OL2W", "title": "Valid Without Year"},
        ]
    }
    with patch("problem1.books_api.requests.get", return_value=mock_resp):
        books = fetch_books_from_api("python")
    assert len(books) == 1
    assert books[0]["source_id"] == "/works/OL2W"
    assert books[0]["author"] == "Unknown Author"
    assert books[0]["publication_year"] is None


def test_save_books_prevents_duplicates(tmp_path: Path) -> None:
    db_path = tmp_path / "books_test.db"
    init_database(db_path)
    sample = [
        {"source_id": "/works/OL1W", "title": "Book A", "author": "Author A", "publication_year": 2020},
        {"source_id": "/works/OL1W", "title": "Book A", "author": "Author A", "publication_year": 2020},
    ]
    inserted, duplicates = save_books(sample, db_path=db_path)
    assert inserted == 1
    assert duplicates == 1
    stored = fetch_all_books(db_path=db_path)
    assert len(stored) == 1
