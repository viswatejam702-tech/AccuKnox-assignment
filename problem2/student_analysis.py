"""Problem 2 (Client): Fetch student scores, compute averages, and save a bar chart."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # Non-interactive backend for reliable CLI/CI rendering
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_API_URL = "http://127.0.0.1:8000/students"
DEFAULT_CHART_PATH = REPO_ROOT / "outputs" / "student_averages.png"

logger = logging.getLogger(__name__)


def fetch_students(api_url: str = DEFAULT_API_URL, timeout: int = 10) -> list[dict[str, Any]]:
    """Fetch student score records from the REST API."""
    try:
        response = requests.get(api_url, timeout=timeout)
        response.raise_for_status()
    except requests.Timeout as exc:
        raise RuntimeError(f"Student API timed out after {timeout}s.") from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Student API request failed: {exc}") from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError("Student API returned malformed JSON.") from exc

    if not isinstance(data, list):
        raise RuntimeError("Expected a JSON list of student records.")
    return data


def clean_scores(raw_scores: Any) -> tuple[list[float], int]:
    """
    Validate numeric scores without silently converting missing values to zero.

    Returns (valid_scores, invalid_or_missing_count).
    """
    if not isinstance(raw_scores, list):
        return [], 1

    valid: list[float] = []
    skipped = 0
    for item in raw_scores:
        if isinstance(item, bool) or item is None:
            skipped += 1
            continue
        try:
            value = float(item)
        except (TypeError, ValueError):
            skipped += 1
            continue
        if np.isnan(value) or np.isinf(value) or not (0.0 <= value <= 100.0):
            skipped += 1
            continue
        valid.append(value)
    return valid, skipped


def analyze_students(records: list[dict[str, Any]]) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Compute per-student averages and summary statistics using pandas and numpy."""
    rows: list[dict[str, Any]] = []
    for rec in records:
        if not isinstance(rec, dict):
            logger.warning("Skipping malformed student record: %r", rec)
            continue
        student_id = rec.get("student_id")
        name = str(rec.get("name") or "").strip()
        if student_id is None or not name:
            logger.warning("Skipping student missing id or name: %r", rec)
            continue

        valid_scores, skipped_count = clean_scores(rec.get("scores"))
        avg_score = round(float(np.mean(valid_scores)), 2) if valid_scores else np.nan
        status = "valid" if valid_scores else "no_valid_scores"

        rows.append(
            {
                "student_id": student_id,
                "name": name,
                "valid_score_count": len(valid_scores),
                "skipped_score_count": skipped_count,
                "average_score": avg_score,
                "status": status,
            }
        )

    df = pd.DataFrame(rows)
    valid_df = df.dropna(subset=["average_score"]) if not df.empty else df

    if valid_df.empty:
        summary: dict[str, Any] = {
            "highest_student": None,
            "highest_average": None,
            "lowest_student": None,
            "lowest_average": None,
            "overall_average": None,
        }
    else:
        top_row = valid_df.loc[valid_df["average_score"].idxmax()]
        low_row = valid_df.loc[valid_df["average_score"].idxmin()]
        summary = {
            "highest_student": str(top_row["name"]),
            "highest_average": float(top_row["average_score"]),
            "lowest_student": str(low_row["name"]),
            "lowest_average": float(low_row["average_score"]),
            "overall_average": round(float(np.mean(valid_df["average_score"])), 2),
        }

    return df, summary


def save_bar_chart(df: pd.DataFrame, chart_path: Path = DEFAULT_CHART_PATH) -> Path:
    """Create and save a labeled Matplotlib bar chart of student average scores."""
    valid_df = df.dropna(subset=["average_score"]) if not df.empty else df
    if valid_df.empty:
        raise ValueError("Cannot generate chart: no students with valid scores.")

    chart_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(valid_df["name"], valid_df["average_score"], color="#1d4ed8", edgecolor="#0f172a")

    ax.set_title("Student Average Test Scores", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Student Name", fontsize=11)
    ax.set_ylabel("Average Score (0–100)", fontsize=11)
    ax.set_ylim(0, 108)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, score in zip(bars, valid_df["average_score"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{score:.2f}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)
    logger.info("Saved student average chart to %s", chart_path)
    return chart_path


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Analyze student test scores and generate bar chart.")
    parser.add_argument("--api-url", default=DEFAULT_API_URL, help="Student scores REST endpoint URL.")
    parser.add_argument("--output", type=Path, default=DEFAULT_CHART_PATH, help="Output chart path.")
    args = parser.parse_args()

    records = fetch_students(api_url=args.api_url)
    df, summary = analyze_students(records)

    print("\n=== Student Score Analysis ===")
    print(df.to_string(index=False))
    print("\n=== Summary ===")
    print(f"Highest performer : {summary['highest_student']} ({summary['highest_average']})")
    print(f"Lowest performer  : {summary['lowest_student']} ({summary['lowest_average']})")
    print(f"Overall average   : {summary['overall_average']}")

    if summary["overall_average"] is not None:
        saved = save_bar_chart(df, chart_path=args.output)
        print(f"\nChart saved to: {saved}")


if __name__ == "__main__":
    main()
