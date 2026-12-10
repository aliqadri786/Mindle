"""Idea card component."""

from __future__ import annotations

import html

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore

from utils.formatting import format_display_date, initials, safe_int
from utils.session import set_state

HEART_FILLED = "♥"
HEART_EMPTY = "♡"


def _status_note(status: str) -> str:
    mapping = {
        "pending": "AI Perspective is being generated. Refresh shortly.",
        "failed": "AI Perspective is temporarily unavailable.",
        "skipped": "AI Perspective is unavailable right now.",
    }
    return mapping.get((status or "").lower(), "")


def _card_css() -> str:
    return """
    <style>
    .iv-card-actions + div[data-testid="stButton"] > button { border-radius:10px !important; }
    .iv-like-on + div[data-testid="stButton"] > button {
        background: rgba(81,70,229,.1) !important;
        color: #5146E5 !important;
        border: 1.5px solid #5146E5 !important;
        box-shadow: none !important;
    }
    .iv-like-off + div[data-testid="stButton"] > button {
        background: #fff !important; color: #747B91 !important;
        border: 1.5px solid #E9EAF2 !important; box-shadow: none !important;
    }
    .iv-share-wrap + div[data-testid="stButton"] > button {
        background: transparent !important; color: #747B91 !important;
        border: 1.5px solid transparent !important; box-shadow: none !important;
    }
    .iv-share-wrap + div[data-testid="stButton"] > button:hover {
        color: #5146E5 !important; background: rgba(81,70,229,.06) !important;
    }
    .iv-regen-wrap + div[data-testid="stButton"] > button {
        background: transparent !important; color: #8067F5 !important;
        border: 1px solid #E9EAF2 !important; box-shadow: none !important;
        font-size: .82rem !important;
    }
    </style>
    """


def render_idea_card(post: dict) -> None:
    if st is None:
        return

    author = html.escape(str(post.get("author_name", "Anonymous")))
    created = format_display_date(post.get("created_at"))
    ai_text = (post.get("ai_summary") or "").strip()
    status = str(post.get("ai_status", "") or "")
    likes = safe_int(post.get("likes_count"))
    liked = bool(post.get("viewer_has_liked"))
    post_id = str(post.get("id", ""))
    content_html = post.get("original_content", "") or ""

    ai_block = ""
    if ai_text:
        ai_block = f"""
        <div class="iv-ai">
          <div class="iv-ai-label">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z"/></svg>
            AI Perspective
          </div>
          <div class="iv-ai-text">{html.escape(ai_text)}</div>
        </div>
        """
    else:
        note = _status_note(status)
        if note:
            ai_block = (
                '<div class="iv-ai"><div class="iv-ai-label">AI Perspective</div>'
                f'<div class="iv-ai-pending">{html.escape(note)}</div></div>'
            )

    st.markdown(
        f"""
        <article class="iv-idea">
          <header class="iv-idea-header">
            <div class="iv-avatar">{html.escape(initials(author))}</div>
            <div>
              <div class="iv-author">{author}</div>
              <div class="iv-date">{html.escape(created)}</div>
            </div>
          </header>
          <div class="iv-idea-body">{content_html}</div>
          {ai_block}
          <footer class="iv-idea-footer">
            <div class="iv-like-count">{HEART_FILLED if liked else HEART_EMPTY} &nbsp;{likes:,} {'Like' if likes == 1 else 'Likes'}</div>
          </footer>
        </article>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(_card_css(), unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([1, 1, 1.3, 2.5], gap="small")
    like_class = "iv-like-on" if liked else "iv-like-off"
    like_label = f"{HEART_FILLED} {'Liked' if liked else 'Like'}"
    with c1:
        st.markdown(f'<div class="iv-card-actions {like_class}"></div>', unsafe_allow_html=True)
        if st.button(like_label, key=f"like_{post_id}_{'on' if liked else 'off'}", use_container_width=True):
            set_state("pending_like", post_id)
            st.rerun()
    with c2:
        st.markdown('<div class="iv-card-actions iv-share-wrap"></div>', unsafe_allow_html=True)
        if st.button("Share", key=f"share_{post_id}", use_container_width=True):
            set_state("pending_share", post_id)
            st.rerun()
    if (not ai_text) and status in {"failed", "skipped", "pending"}:
        with c3:
            st.markdown('<div class="iv-card-actions iv-regen-wrap"></div>', unsafe_allow_html=True)
            if st.button("Regenerate AI", key=f"regen_{post_id}", help="Generate the AI explanation again", use_container_width=True):
                set_state("pending_regen", post_id)
                st.rerun()
