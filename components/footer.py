"""Footer component."""

from __future__ import annotations

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore


def render_footer() -> None:
    if st is None:
        return
    st.markdown(
        """
        <footer class="iv-footer">
          <strong>IdeaVerse</strong> &nbsp;·&nbsp; Every great idea deserves to be heard.<br/>
          Built for curious minds everywhere.
        </footer>
        """,
        unsafe_allow_html=True,
    )
