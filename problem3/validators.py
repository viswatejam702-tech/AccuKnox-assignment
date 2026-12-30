"""Validation helpers for Problem 3 (CSV user import)."""

from __future__ import annotations

import re

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def validate_name(raw_name: str | None) -> str | None:
    """Return stripped non-empty name, or None if invalid."""
    if raw_name is None:
        return None
    name = str(raw_name).strip()
    if not name:
        return None
    return name


def normalize_and_validate_email(raw_email: str | None) -> str | None:
    """Lowercase, strip, and validate an email address; return None if invalid."""
    if raw_email is None:
        return None
    email = str(raw_email).strip().lower()
    if not email or not EMAIL_REGEX.match(email):
        return None
    return email
