"""Hero section."""

from __future__ import annotations

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore


def render_hero() -> None:
    if st is None:
        return
    st.markdown(
        """
        <section class="iv-hero">
          <span class="iv-eyebrow">A community for original thinking</span>
          <h1>Every great idea deserves <em>to be heard.</em></h1>
          <p>Share your thoughts, discover fresh perspectives, and get inspired by ideas from people around the world.</p>
          <div class="iv-hero-buttons">
            <a class="iv-hero-btn iv-hero-btn-primary" href="?view=share" target="_self">Share Your Idea</a>
            <a class="iv-hero-btn iv-hero-btn-ghost" href="?view=explore" target="_self">Explore Ideas</a>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
