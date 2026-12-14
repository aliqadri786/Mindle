"""Public ideas feed component."""

from __future__ import annotations

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore

from components.idea_card import render_idea_card
from utils.session import get_state, set_state

SORT_OPTIONS = {
    "Latest Ideas": "latest",
    "Most Liked": "most_liked",
    "Oldest Ideas": "oldest",
}
REVERSE_SORT = {v: k for k, v in SORT_OPTIONS.items()}


def render_feed_header() -> None:
    if st is None:
        return
    st.markdown(
        """
        <div class="iv-section-head">
          <div class="iv-section-kicker">The community</div>
          <h2 class="iv-section-title">Explore Ideas</h2>
          <p class="iv-section-sub">Fresh perspectives from people around the world.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sort_control(on_sort_change) -> None:
    if st is None:
        return
    current = get_state("feed_sort", "latest")
    labels = list(SORT_OPTIONS.keys())
    index = labels.index(REVERSE_SORT.get(current, "Latest Ideas")) if REVERSE_SORT.get(current) in labels else 0
    choice = st.segmented_control(
        "Sort ideas",
        options=labels,
        default=labels[index],
        key="feed_sort_segmented",
        label_visibility="collapsed",
    )
    selected = SORT_OPTIONS[choice]
    if selected != current:
        set_state("feed_sort", selected)
        on_sort_change(selected)


def render_feed(posts: list[dict], *, has_more: bool, loading: bool, error: str = "") -> None:
    if st is None:
        return
    if loading and not posts:
        return

    if error:
        st.markdown(
            f'<div class="iv-notice error">{html_escape(error)}</div>',
            unsafe_allow_html=True,
        )
        return

    if not posts:
        st.markdown(
            """
            <div class="iv-empty">
              <div class="iv-empty-icon">&#10022;</div>
              <h3>No ideas here yet</h3>
              <p>Be the first to share something worth hearing.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Each card is wrapped in its own st.container (see idea_card.py) for premium styling.
    for post in posts:
        render_idea_card(post)

    if has_more:
        c1, c2, c3 = st.columns([1, 1.4, 1])
        with c2:
            if st.button("Load More", key="load_more_btn", use_container_width=True):
                set_state("pending_load_more", True)
                st.rerun()
    else:
        st.markdown(
            '<p class="iv-muted" style="text-align:center;margin-top:1.5rem;font-size:.88rem;">You are all caught up.</p>',
            unsafe_allow_html=True,
        )


def html_escape(value: str) -> str:
    import html

    return html.escape(value or "")
