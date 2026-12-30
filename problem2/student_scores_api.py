"""Problem 2 (Server): Local FastAPI service returning sample student scores."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI

app = FastAPI(title="AccuKnox Student Scores API", version="1.0.0")

# Sample dataset — includes valid lists, a missing value (None), and one student with no scores
# so the client clearly demonstrates missing/invalid score handling.
SAMPLE_STUDENTS: list[dict[str, Any]] = [
    {"student_id": 1, "name": "Student A", "scores": [85, 90, 78]},
    {"student_id": 2, "name": "Student B", "scores": [72, 80, 88]},
    {"student_id": 3, "name": "Student C", "scores": [94, 89, 92]},
    {"student_id": 4, "name": "Student D", "scores": [65, None, 71]},
    {"student_id": 5, "name": "Student E", "scores": [88, 76, 84]},
    {"student_id": 6, "name": "Student F", "scores": []},
]


@app.get("/health")
def health() -> dict[str, str]:
    """Simple readiness probe."""
    return {"status": "ok"}


@app.get("/students")
def get_students() -> list[dict[str, Any]]:
    """Return sample student test score records."""
    return SAMPLE_STUDENTS
