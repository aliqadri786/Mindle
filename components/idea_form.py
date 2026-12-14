"""Idea submission form component — premium."""

from __future__ import annotations

import html

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore

from utils.sanitization import html_to_plain_text
from utils.session import get_state, set_state

TOOLBAR = [
    [{"header": [1, 2, 3, False]}],
    ["bold", "italic", "underline", "strike"],
    [{"list": "ordered"}, {"list": "bullet"}],
    ["blockquote", "link"],
    ["clean"],
]


def _editor(value: str = "", key: str = "idea_editor") -> str:
    try:
        from streamlit_quill import st_quill

        return st_quill(
            value=value,
            placeholder="Write your idea here. What problem does it solve? Why does it matter?",
            html=True,
            toolbar=TOOLBAR,
            key=key,
            readonly=False,
        ) or ""
    except Exception:  # pragma: no cover
        if st is not None:
            st.markdown(
                '<div class="iv-notice error">Rich-text editor unavailable. '
                "Please install all packages in <code>requirements.txt</code> "
                "(including <code>pyarrow</code>).</div>",
                unsafe_allow_html=True,
            )
        return ""


def render_idea_form(title: str = "What's on your mind?") -> tuple[str, str, bool]:
    """Render the form and return (name, html, submitted)."""
    if st is None:
        return "", "", False

    with st.container(key="idea_form_card"):
        st.markdown(
            """
            <div class="iv-section-head">
              <div class="iv-section-kicker">Your voice matters</div>
              <h2 class="iv-section-title">Share an Idea</h2>
              <p class="iv-section-sub">It takes less than a minute. We'll add an AI perspective automatically.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="iv-field-label">Your name</div>', unsafe_allow_html=True)
        name = st.text_input(
            "Your name",
            value=get_state("form_name", ""),
            max_chars=60,
            placeholder="e.g. Alex Morgan",
            key="form_name_input",
            label_visibility="collapsed",
        )
        set_state("form_name", name)

        st.markdown('<div class="iv-spacer-sm"></div>', unsafe_allow_html=True)
        st.markdown('<div class="iv-field-label">Your idea</div>', unsafe_allow_html=True)

        editor_key = get_state("form_idea_key", "idea_editor_1")
        editor_value = html.unescape(_editor(value=get_state("form_idea_html", ""), key=editor_key) or "")
        set_state("form_idea_html", editor_value)

        plain = html_to_plain_text(editor_value)
        count = len(plain.strip())
        over = count > 10000
        st.markdown(
            f'<div class="iv-char-count{" over" if over else ""}">{count:,} / 10,000 characters</div>',
            unsafe_allow_html=True,
        )

        st.markdown('<div class="iv-spacer"></div>', unsafe_allow_html=True)
        submit = st.button("Share My Idea", key="submit_idea_btn", type="primary", use_container_width=False)

    return name, editor_value if submit else "", submit
