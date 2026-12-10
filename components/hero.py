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
          <span class="iv-eyebrow"><span class="iv-eyebrow-dot"></span>A community for original thinking</span>
          <h1>Every great idea deserves <em>to be heard.</em></h1>
          <p>Share your thoughts, discover fresh perspectives, and get inspired by ideas from people around the world.</p>
          <div class="iv-hero-buttons">
            <a class="iv-hero-btn iv-hero-btn-primary" href="?view=share">Share Your Idea</a>
            <a class="iv-hero-btn iv-hero-btn-ghost" href="?view=explore">Explore Ideas</a>
          </div>
        </section>
        <style>
        .iv-hero-btn {
          display:inline-flex;align-items:center;justify-content:center;
          padding:0.75rem 1.6rem;border-radius:12px;font-weight:700;font-size:0.96rem;
          text-decoration:none;transition:all .18s ease;
        }
        .iv-hero-btn-primary {
          background:linear-gradient(100deg,#5146E5,#8067F5);color:#fff;
          box-shadow:0 8px 22px rgba(81,70,229,.24);
        }
        .iv-hero-btn-primary:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(81,70,229,.32);color:#fff;}
        .iv-hero-btn-ghost{background:#fff;color:#5146E5;border:1.5px solid #E9EAF2;}
        .iv-hero-btn-ghost:hover{border-color:#5146E5;transform:translateY(-2px);color:#5146E5;}
        </style>
        """,
        unsafe_allow_html=True,
    )
