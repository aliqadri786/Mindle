"""Input validation helpers for IdeaVerse."""

from __future__ import annotations

import re
from dataclasses import dataclass

from utils.sanitization import html_to_plain_text, sanitize_rich_text

NAME_MIN = 1
NAME_MAX = 60
IDEA_MAX_PLAIN = 10000
IDEA_MAX_HTML = 12000

# Allow letters (including unicode), marks, numbers, spaces, and common name punctuation.
_NAME_ALLOWED_RE = re.compile(r"^[\w\s\.\-\'’]+$", re.UNICODE)
# Collapse excessive whitespace
_MULTI_SPACE_RE = re.compile(r"\s+")


@dataclass
class ValidationResult:
    ok: bool
    value: str = ""
    error: str = ""


def validate_name(raw: str | None) -> ValidationResult:
    name = (raw or "").strip()
    name = _MULTI_SPACE_RE.sub(" ", name)
    if not name:
        return ValidationResult(False, "", "Please enter your name.")
    if len(name) > NAME_MAX:
        return ValidationResult(False, name, f"Name must be {NAME_MAX} characters or fewer.")
    if not _NAME_ALLOWED_RE.match(name):
        return ValidationResult(
            False,
            name,
            "Name can include letters, numbers, spaces, apostrophes, periods, and hyphens.",
        )
    return ValidationResult(True, name, "")


@dataclass
class IdeaValidationResult:
    ok: bool
    html: str = ""
    plain_text: str = ""
    error: str = ""


def validate_idea(raw_html: str | None, max_plain: int = IDEA_MAX_PLAIN) -> IdeaValidationResult:
    html = sanitize_rich_text(raw_html or "")
    plain = html_to_plain_text(html)
    plain = plain.strip()

    if not plain:
        return IdeaValidationResult(False, "", "", "Please share your idea before submitting.")
    if len(plain) > max_plain:
        return IdeaValidationResult(
            False,
            html,
            plain,
            f"Your idea is {len(plain):,} characters. Please keep it under {max_plain:,} characters.",
        )
    if len(html) > IDEA_MAX_HTML:
        return IdeaValidationResult(
            False,
            html,
            plain,
            "Your formatted idea is too large. Please shorten it and try again.",
        )
    return IdeaValidationResult(True, html, plain, "")


def character_count(plain_text: str) -> int:
    return len((plain_text or "").strip())
