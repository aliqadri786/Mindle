"""Application configuration for IdeaVerse."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

try:
    import streamlit as st
except Exception:  # pragma: no cover - allows import outside Streamlit
    st = None  # type: ignore


def _secret(key: str, default: Any = None) -> Any:
    """Read from Streamlit secrets, then environment, then default."""
    if st is not None:
        try:
            if key in st.secrets:
                return st.secrets[key]
        except Exception:
            # secrets.toml may be missing in local/dev contexts
            pass
    return os.getenv(key, default)


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    supabase_key: str
    groq_api_key: str
    groq_model: str
    app_name: str = "IdeaVerse"
    tagline: str = "Every great idea deserves to be heard."
    page_size: int = 10
    max_name_length: int = 60
    max_idea_length: int = 10000
    idea_rate_limit: int = 5
    idea_rate_window_seconds: int = 600
    groq_timeout_seconds: float = 20.0
    groq_max_retries: int = 2


def get_settings() -> Settings:
    return Settings(
        supabase_url=str(_secret("SUPABASE_URL", "")).strip(),
        supabase_key=str(_secret("SUPABASE_KEY", "")).strip(),
        groq_api_key=str(_secret("GROQ_API_KEY", "")).strip(),
        groq_model=str(_secret("GROQ_MODEL", "openai/gpt-oss-20b")).strip()
        or "openai/gpt-oss-20b",
        page_size=int(_secret("PAGE_SIZE", 10)),
        idea_rate_limit=int(_secret("IDEA_RATE_LIMIT", 5)),
        idea_rate_window_seconds=int(_secret("IDEA_RATE_WINDOW_SECONDS", 600)),
    )


def missing_config(settings: Settings) -> list[str]:
    missing: list[str] = []
    if not settings.supabase_url:
        missing.append("SUPABASE_URL")
    if not settings.supabase_key:
        missing.append("SUPABASE_KEY")
    # GROQ_API_KEY is optional at runtime (we degrade gracefully) but surfaced in UI
    return missing


def has_groq(settings: Settings) -> bool:
    return bool(settings.groq_api_key)
