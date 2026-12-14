"""Header component — single navigation, same-tab."""

from __future__ import annotations

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore

from utils.session import get_state

LOGO_SVG = """<svg width="38" height="38" viewBox="0 0 44 44" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
<defs><linearGradient id="hg" x1="4" y1="4" x2="40" y2="40" gradientUnits="userSpaceOnUse"><stop stop-color="#5146E5"/><stop offset="1" stop-color="#8067F5"/></linearGradient></defs>
<rect x="2" y="2" width="40" height="40" rx="14" fill="url(#hg)"/>
<path d="M22 11.5C17.3 11.5 13.5 15.1 13.5 19.6c0 2.8 1.5 5.2 3.7 6.7.7.5 1.1 1.3 1.1 2.2V29.5h7.3v-1c0-.9.4-1.7 1.1-2.2 2.2-1.5 3.7-3.9 3.7-6.7 0-4.5-3.8-8.1-8.4-8.1Z" fill="#fff" fill-opacity=".95"/>
<circle cx="22" cy="19.2" r="2.3" fill="#20BFA9"/>
<path d="M18.5 31.5h7M19.8 33.8h4.4" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>
</svg>"""


def render_header() -> None:
    if st is None:
        return
    active = get_state("active_view", "home")

    def nav_class(view: str) -> str:
        base = "iv-nav-link"
        if view == "share":
            return f"{base} iv-nav-cta"
        return f"{base} active" if active == view else base

    st.markdown(
        f"""
        <div class="iv-header">
          <a class="iv-brand" href="?view=home" target="_self" aria-label="IdeaVerse home">
            <span>{LOGO_SVG}</span>
            <span class="iv-brand-name">Idea<span>Verse</span></span>
          </a>
          <nav class="iv-nav">
            <a class="{nav_class('explore')}" href="?view=explore" target="_self">Explore Ideas</a>
            <a class="{nav_class('share')}" href="?view=share" target="_self">Share an Idea</a>
            <a class="{nav_class('about')}" href="?view=about" target="_self">About</a>
          </nav>
        </div>
        """,
        unsafe_allow_html=True,
    )
