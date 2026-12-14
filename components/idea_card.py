"""Idea card component — premium feed card inside a real container."""

from __future__ import annotations

import html

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore

from utils.formatting import format_relative_date, initials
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


def _share_url(post_id: str) -> str:
    return f"?view=explore&post={post_id}"


def render_idea_card(post: dict, base_url: str = "") -> None:
    """Render one idea inside a container-scoped card."""
    if st is None:
        return

    post_id = str(post.get("id", ""))
    container_key = f"idea_{post_id}"
    author = html.escape(str(post.get("author_name", "Anonymous")))
    created = format_relative_date(post.get("created_at"))
    full_date = post.get("created_at")
    ai_text = (post.get("ai_summary") or "").strip()
    status = str(post.get("ai_status", "") or "")
    likes = int(post.get("likes_count", 0) or 0)
    liked = bool(post.get("viewer_has_liked"))
    content_html = html.unescape(post.get("original_content", "") or "")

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

    # ---- Visual card (self-contained HTML) ----
    st.markdown(
        f"""
        <article class="iv-idea">
          <header class="iv-idea-header">
            <div class="iv-avatar">{html.escape(initials(author))}</div>
            <div>
              <div class="iv-author">{author}</div>
              <div class="iv-date" title="{html.escape(str(full_date))}">{html.escape(created)}</div>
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

    # ---- Action buttons (inside same container) ----
    c1, c2, c3, c4 = st.columns([1, 1, 1.4, 2.6], gap="small")
    with c1:
        if st.button(
            f"{HEART_FILLED} {'Liked' if liked else 'Like'}",
            key=f"like_{post_id}",
            use_container_width=True,
        ):
            set_state("pending_like", post_id)
            st.rerun()
    with c2:
        if st.button("Share", key=f"share_{post_id}", use_container_width=True):
            set_state("pending_share", post_id)
            st.session_state["share_url"] = _share_url(post_id)
            st.session_state["share_title"] = author
            st.rerun()
    if (not ai_text) and status in {"failed", "skipped", "pending"}:
        with c3:
            if st.button("Regenerate AI", key=f"regen_{post_id}", use_container_width=True):
                set_state("pending_regen", post_id)
                st.rerun()
