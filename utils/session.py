"""Streamlit session-state helpers."""

from __future__ import annotations

import secrets
import time
from typing import Any

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore


DEFAULTS: dict[str, Any] = {
    "active_view": "home",
    "feed_sort": "latest",
    "feed_offset": 0,
    "feed_posts": [],
    "feed_has_more": True,
    "feed_loaded": False,
    "feed_loading": False,
    "stats": None,
    "stats_loaded": False,
    "form_name": "",
    "form_idea_html": "",
    "form_idea_key": "idea_editor_1",
    "form_last_submission": None,
    "form_submitting": False,
    "flash_message": None,
    "auth_user_id": None,
    "auth_error": None,
    "submission_timestamps": [],
    "pending_scroll_target": None,
    "like_busy": {},
}


def init_session_state() -> None:
    if st is None:
        return
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_state(key: str, default: Any = None) -> Any:
    if st is None:
        return default
    return st.session_state.get(key, default)


def set_state(key: str, value: Any) -> None:
    if st is None:
        return
    st.session_state[key] = value


def flash(level: str, message: str) -> None:
    set_state("flash_message", {"level": level, "message": message, "ts": time.time()})


def pop_flash() -> dict | None:
    if st is None:
        return None
    msg = st.session_state.get("flash_message")
    st.session_state["flash_message"] = None
    return msg


def bump_idea_editor() -> None:
    """Reset the rich-text editor by changing its widget key."""
    set_state("form_idea_html", "")
    set_state("form_idea_key", f"idea_editor_{secrets.token_hex(4)}")


def navigate_to(view: str) -> None:
    set_state("active_view", view)
    if view == "explore":
        set_state("pending_scroll_target", "feed")
    elif view == "share":
        set_state("pending_scroll_target", "share")
    elif view == "about":
        set_state("pending_scroll_target", "about")


def reset_feed() -> None:
    set_state("feed_posts", [])
    set_state("feed_offset", 0)
    set_state("feed_has_more", True)
    set_state("feed_loaded", False)


def rate_limit_allows(limit: int, window_seconds: int) -> tuple[bool, int]:
    """Simple per-session rate limit. Returns (allowed, seconds_until_reset)."""
    if st is None:
        return True, 0
    now = time.time()
    timestamps = [t for t in st.session_state.get("submission_timestamps", []) if now - t < window_seconds]
    st.session_state["submission_timestamps"] = timestamps
    if len(timestamps) >= limit:
        retry_after = max(1, int(window_seconds - (now - timestamps[0])))
        return False, retry_after
    return True, 0


def record_submission() -> None:
    if st is None:
        return
    timestamps = list(st.session_state.get("submission_timestamps", []))
    timestamps.append(time.time())
    st.session_state["submission_timestamps"] = timestamps
