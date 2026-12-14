"""Formatting helpers for IdeaVerse."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

try:
    from dateutil import parser as date_parser  # type: ignore
except Exception:  # pragma: no cover
    date_parser = None


def parse_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        if date_parser is not None:
            try:
                dt = date_parser.parse(text)
            except Exception:
                return None
        else:
            try:
                dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
            except Exception:
                return None
    else:
        return None

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def format_display_date(value: Any) -> str:
    dt = parse_datetime(value)
    if dt is None:
        return ""
    local_like = dt  # Stored/displayed in UTC; label keeps it clear and consistent.
    # Format: "December 10, 2026 at 08:30 PM UTC"
    return local_like.strftime("%B %d, %Y at %I:%M %p UTC").replace(" 0", " ")


def format_short_date(value: Any) -> str:
    dt = parse_datetime(value)
    if dt is None:
        return ""
    return dt.strftime("%b %d, %Y").replace(" 0", " ")


def format_relative_date(value: Any) -> str:
    dt = parse_datetime(value)
    if dt is None:
        return ""
    now = datetime.now(timezone.utc)
    delta = now - dt
    secs = int(delta.total_seconds())
    if secs < 60:
        return "just now"
    mins = secs // 60
    if mins < 60:
        return f"{mins}m ago"
    hours = mins // 60
    if hours < 24:
        return f"{hours}h ago"
    days = hours // 24
    if days < 7:
        return f"{days}d ago"
    return dt.strftime("%b %d, %Y")


def initials(name: str) -> str:
    parts = [p for p in (name or "").strip().split() if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        token = parts[0]
        chars = [c for c in token if c.isalnum()]
        return ("".join(chars[:2]) or token[:2]).upper()
    return (parts[0][0] + parts[-1][0]).upper()


def pluralize(count: int, singular: str, plural: str | None = None) -> str:
    if plural is None:
        plural = singular + "s"
    return singular if count == 1 else plural


def safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default
