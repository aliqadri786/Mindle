"""Community statistics band."""

from __future__ import annotations

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore

from utils.formatting import safe_int


def _fmt(value: int) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M".replace(".0M", "M")
    if value >= 10_000:
        return f"{value / 1_000:.1f}k".replace(".0k", "k")
    return f"{value:,}"


def render_statistics(stats: dict | None) -> None:
    if st is None or not stats:
        return
    total_ideas = safe_int(stats.get("total_ideas"))
    total_likes = safe_int(stats.get("total_likes"))
    contributors = safe_int(stats.get("unique_contributors"))
    st.markdown(
        f"""
        <div class="iv-stats">
          <div class="iv-stat"><div class="iv-stat-value">{_fmt(total_ideas)}</div><div class="iv-stat-label">Total Ideas</div></div>
          <div class="iv-stat"><div class="iv-stat-value">{_fmt(total_likes)}</div><div class="iv-stat-label">Total Likes</div></div>
          <div class="iv-stat"><div class="iv-stat-value">{_fmt(contributors)}</div><div class="iv-stat-label">Unique Contributors</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
