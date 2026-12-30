"""Offline unit tests for Problem 2 (student score analysis + chart)."""

from __future__ import annotations

from pathlib import Path

from problem2.student_analysis import analyze_students, clean_scores, save_bar_chart


def test_clean_scores_skips_missing_and_invalid() -> None:
    valid, skipped = clean_scores([80, None, "abc", -5, 105, True, 90])
    assert valid == [80.0, 90.0]
    assert skipped == 5


def test_analyze_students_empty_scores_not_zero() -> None:
    records = [
        {"student_id": 1, "name": "Alice", "scores": [80, 100]},
        {"student_id": 2, "name": "Bob", "scores": []},
        {"student_id": 3, "name": "Carol", "scores": [60, None, 80]},
    ]
    df, summary = analyze_students(records)
    bob_row = df[df["name"] == "Bob"].iloc[0]
    assert bob_row["status"] == "no_valid_scores"
    assert summary["highest_student"] == "Alice"
    assert summary["highest_average"] == 90.0
    assert summary["lowest_student"] == "Carol"
    assert summary["lowest_average"] == 70.0
    assert summary["overall_average"] == 80.0


def test_save_bar_chart_creates_png(tmp_path: Path) -> None:
    records = [
        {"student_id": 1, "name": "Student A", "scores": [85, 90, 78]},
        {"student_id": 2, "name": "Student B", "scores": [72, 80, 88]},
    ]
    df, _ = analyze_students(records)
    out_file = tmp_path / "student_averages.png"
    saved = save_bar_chart(df, chart_path=out_file)
    assert saved.exists()
    assert saved.stat().st_size > 0
