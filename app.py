"""IdeaVerse — a premium public idea-sharing community.

Run with: streamlit run app.py
"""

from __future__ import annotations

import html as _html
import json
import logging

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None  # type: ignore

try:
    import streamlit.components.v1 as components
except Exception:  # pragma: no cover
    components = None  # type: ignore

from components import footer, header, hero, idea_feed, idea_form, statistics
from config import get_settings, has_groq, missing_config
from services.post_service import PostService
from utils import styles
from utils.session import (
    bump_idea_editor,
    flash,
    get_state,
    init_session_state,
    pop_flash,
    rate_limit_allows,
    record_submission,
    reset_feed,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ideaverse")

st.set_page_config(
    page_title="IdeaVerse — Every great idea deserves to be heard",
    page_icon="assets/logo.svg",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"Get Help": None, "Report a bug": None, "About": "IdeaVerse"},
)

styles.inject_css()
init_session_state()

SETTINGS = get_settings()
SERVICE = PostService(SETTINGS)


def _sync_view_from_query() -> None:
    if st is None:
        return
    try:
        view = st.query_params.get("view")
    except Exception:
        view = None
    valid = {"home", "explore", "share", "about"}
    if view in valid and view != get_state("active_view", "home"):
        st.session_state["active_view"] = view


def _render_flash() -> None:
    if st is None:
        return
    msg = pop_flash()
    if not msg:
        return
    level = msg.get("level", "info")
    text = msg.get("message", "")
    st.markdown(
        f'<div class="iv-notice {_html.escape(level)}">{_html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def _load_stats(force: bool = False) -> None:
    if st is None:
        return
    if get_state("stats_loaded") and not force:
        return
    result = SERVICE.get_stats()
    st.session_state["stats"] = result["stats"]
    st.session_state["stats_loaded"] = True


def _refresh_feed(force: bool = False) -> None:
    if st is None:
        return
    if get_state("feed_loading"):
        return
    sort = get_state("feed_sort", "latest")
    if not force and get_state("feed_loaded"):
        return

    st.session_state["feed_loading"] = True
    result = SERVICE.list_posts(sort=sort, limit=SETTINGS.page_size, offset=0)
    st.session_state["feed_posts"] = result["posts"]
    st.session_state["feed_offset"] = len(result["posts"])
    st.session_state["feed_has_more"] = result["has_more"]
    st.session_state["feed_loaded"] = True
    st.session_state["feed_loading"] = False
    st.session_state["feed_error"] = "" if result["ok"] else result["error"]
    st.session_state["stats_loaded"] = False
    _load_stats(force=True)


def _load_more() -> None:
    sort = get_state("feed_sort", "latest")
    result = SERVICE.list_posts(
        sort=sort,
        limit=SETTINGS.page_size,
        offset=int(get_state("feed_offset", 0)),
    )
    if result["posts"]:
        existing = list(get_state("feed_posts", []))
        seen = {str(p.get("id")) for p in existing}
        for p in result["posts"]:
            if str(p.get("id")) not in seen:
                existing.append(p)
                seen.add(str(p.get("id")))
        st.session_state["feed_posts"] = existing
    st.session_state["feed_offset"] = int(get_state("feed_offset", 0)) + len(result["posts"])
    st.session_state["feed_has_more"] = result["has_more"]


def _replace_post(updated: dict) -> None:
    posts = list(get_state("feed_posts", []))
    for i, p in enumerate(posts):
        if str(p.get("id")) == str(updated.get("id")):
            posts[i] = updated
            break
    st.session_state["feed_posts"] = posts


def _handle_actions() -> None:
    """Process one queued action per rerun."""
    if st is None:
        return

    pending_share = get_state("pending_share")
    if pending_share:
        st.session_state["pending_share"] = None
        result = SERVICE.toggle_share(str(pending_share))
        if result["ok"]:
            posts = list(get_state("feed_posts", []))
            for p in posts:
                if str(p.get("id")) == str(pending_share):
                    p["viewer_has_shared"] = result["shared"]
                    if result["shares_count"] is not None:
                        p["shares_count"] = result["shares_count"]
                    break
            st.session_state["feed_posts"] = posts
            st.session_state["stats_loaded"] = False
        else:
            flash("error", result["error"] or "Could not share this idea.")
        st.session_state["share_url"] = _share_url(pending_share)
        st.rerun()

    pending_like = get_state("pending_like")
    if pending_like:
        st.session_state["pending_like"] = None
        result = SERVICE.toggle_like(str(pending_like))
        if result["ok"]:
            posts = list(get_state("feed_posts", []))
            for p in posts:
                if str(p.get("id")) == str(pending_like):
                    p["viewer_has_liked"] = result["liked"]
                    if result["likes_count"] is not None:
                        p["likes_count"] = result["likes_count"]
                    break
            st.session_state["feed_posts"] = posts
            st.session_state["stats_loaded"] = False
        else:
            flash("error", result["error"] or "Could not update your like.")
        st.rerun()

    pending_regen = get_state("pending_regen")
    if pending_regen:
        st.session_state["pending_regen"] = None
        with st.spinner("Generating AI perspective…"):
            result = SERVICE.regenerate_ai(str(pending_regen))
        if result.ok and result.post:
            _replace_post(result.post)
            flash("success", "AI perspective generated.")
        else:
            flash("error", result.error or "Could not generate the AI perspective.")
        st.rerun()

    if get_state("pending_load_more"):
        st.session_state["pending_load_more"] = False
        _load_more()
        st.rerun()


def _render_config_notice() -> None:
    if st is None:
        return
    missing = missing_config(SETTINGS)
    if missing:
        keys = ", ".join(f"<code>{k}</code>" for k in missing)
        st.markdown(
            f"""
            <div class="iv-config">
              <strong>Setup needed.</strong> Add {keys} to <code>.streamlit/secrets.toml</code>
              (see <code>.streamlit/secrets.toml.example</code>) and run the SQL scripts in
              <code>database/</code>. The app will show this notice until configuration is complete.
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif not has_groq(SETTINGS):
        st.markdown(
            """
            <div class="iv-config">
              <strong>AI explanations are disabled.</strong> Add <code>GROQ_API_KEY</code> to
              <code>.streamlit/secrets.toml</code> to enable AI perspectives. Ideas still publish normally.
            </div>
            """,
            unsafe_allow_html=True,
        )


def _share_url(post_id: str) -> str:
    return f"?view=explore&post={post_id}"


def render_share_panel() -> None:
    """Show a copy-to-clipboard share link for the selected idea."""
    if st is None:
        return
    url = get_state("share_url")
    if not url:
        return
    title = get_state("share_title") or ""
    base = ""
    try:
        cu = getattr(getattr(st, "context", None), "url", None)
        base = str(cu or "").rstrip("?")
    except Exception:
        pass
    full = base + url

    with st.container(key="share_panel"):
        st.markdown(
            f'<div class="iv-spacer-sm"></div><div class="iv-notice info">'
            f'<strong>Share "{_html.escape(title)}"</strong> — copy the link below:</div>',
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns([4, 1, 0.5])
        with c1:
            st.text_input("Link", value=full, key="share_link_input", label_visibility="collapsed")
        with c2:
            if components is not None:
                components.html(
                    f"""
                    <button id="copybtn" style="background:#5146E5;color:#fff;border:none;padding:0.5rem 0.95rem;border-radius:8px;cursor:pointer;font-weight:700;font-family:Inter;white-space:nowrap">Copy</button>
                    <script>
                    (function(){{
                      var btn = document.getElementById('copybtn');
                      var text = {json.dumps(full)};
                      btn.addEventListener('click', function(){{
                        try {{ navigator.clipboard.writeText(text); }} catch (e) {{ }}
                        btn.textContent = 'Copied!';
                        btn.style.background = '#20BFA9';
                        setTimeout(function(){{ btn.textContent='Copy'; btn.style.background='#5146E5'; }}, 1400);
                      }});
                    }})();
                    </script>
                    """,
                    height=44,
                )
        with c3:
            if st.button("Dismiss", key="dismiss_share_btn"):
                st.session_state["share_url"] = None
                st.session_state["share_title"] = None
                st.rerun()


def _render_about() -> None:
    st.markdown(
        """
        <div class="iv-section-head">
          <div class="iv-section-kicker">Our mission</div>
          <h2 class="iv-section-title">About IdeaVerse</h2>
          <p class="iv-section-sub">A home for ideas worth sharing.</p>
        </div>
        <div class="iv-card iv-about">
          <p><strong>IdeaVerse</strong> is a public community built on a simple belief:
          <em>every great idea deserves to be heard.</em> No registration, no gatekeeping —
          just people sharing thoughts, suggestions, and creative sparks with the world.</p>
          <p>Every idea you publish is paired with an <strong>AI Perspective</strong>: a short,
          grounded explanation generated to help others understand the heart of your idea.
          The AI never changes or replaces what you wrote — your words always come first.</p>
          <h3>How it works</h3>
          <p>Write your idea, add a little formatting if you like, and hit publish. Your idea
          appears instantly in the public feed, where anyone can read it, like it, and share it.
          Browse by latest, most liked, or oldest to discover what resonate with the community.</p>
          <h3>Privacy &amp; safety</h3>
          <p>You can browse without an account. Likes are tied to a private anonymous identity
          so each person can like a post once — without ever asking you to sign up. All submitted
          HTML is sanitized to keep the community safe.</p>
          <p style="margin-top:1.2rem">© 2026 IdeaVerse. Built by <strong>Ali Akbar</strong>. All rights reserved.</p>
          <div style="margin-top:1.4rem">
            <a class="iv-nav-link" href="https://github.com/aliqadri786/" target="_blank">&#10004;&nbsp; GitHub</a>
            <a class="iv-nav-link" href="https://www.linkedin.com/in/ali-akbar-qadri/" target="_blank">&#128279;&nbsp; LinkedIn</a>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_home() -> None:
    hero.render_hero()
    _load_stats()
    statistics.render_statistics(get_state("stats"))
    st.markdown('<div class="iv-spacer" style="height:2.2rem"></div>', unsafe_allow_html=True)
    idea_feed.render_feed_header()
    idea_feed.render_sort_control(lambda _: (_reset_and_load()))
    _refresh_feed()
    idea_feed.render_feed(
        get_state("feed_posts", []),
        has_more=get_state("feed_has_more", True),
        loading=get_state("feed_loading", False),
        error=get_state("feed_error", ""),
    )


def _render_explore() -> None:
    st.markdown('<div style="height:1rem"></div>', unsafe_allow_html=True)
    idea_feed.render_feed_header()
    idea_feed.render_sort_control(lambda _: (_reset_and_load()))
    _refresh_feed()
    idea_feed.render_feed(
        get_state("feed_posts", []),
        has_more=get_state("feed_has_more", True),
        loading=get_state("feed_loading", False),
        error=get_state("feed_error", ""),
    )


def _reset_and_load() -> None:
    reset_feed()
    _refresh_feed(force=True)


def _render_share() -> None:
    name, idea_html, submitted = idea_form.render_idea_form()
    if not submitted:
        return

    st.session_state["form_submitting"] = True
    allowed, retry = rate_limit_allows(SETTINGS.idea_rate_limit, SETTINGS.idea_rate_window_seconds)
    if not allowed:
        flash("warning", f"Please wait {retry}s before sharing another idea.")
        st.session_state["form_submitting"] = False
        st.rerun()

    with st.spinner("Publishing your idea and adding an AI perspective…"):
        result = SERVICE.submit_idea(name_raw=name, idea_html_raw=idea_html)

    st.session_state["form_submitting"] = False

    if not result.ok:
        flash("error", result.error or "Your idea could not be published. Please try again.")
        st.rerun()

    record_submission()
    st.session_state["form_last_submission"] = result.post
    bump_idea_editor()
    st.session_state["form_name"] = ""
    reset_feed()
    st.session_state["stats_loaded"] = False
    _load_stats(force=True)

    if result.warning:
        flash("warning", result.warning)
    else:
        flash("success", "Your idea is live in the community feed!")
    st.session_state["active_view"] = "explore"
    try:
        st.query_params["view"] = "explore"
    except Exception:
        pass
    st.rerun()


def main() -> None:
    if st is None:
        return
    _sync_view_from_query()
    _handle_actions()
    header.render_header()
    _render_config_notice()
    _render_flash()
    render_share_panel()
    view = get_state("active_view", "home")
    if view == "share":
        _render_share()
    elif view == "explore":
        _render_explore()
    elif view == "about":
        _render_about()
    else:
        _render_home()
    footer.render_footer()


if __name__ == "__main__":
    main()
