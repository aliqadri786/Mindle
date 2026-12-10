"""Global premium CSS for IdeaVerse.

Injected once via st.markdown. All styles are scoped to avoid clashing with
Streamlit internals where practical.
"""

from __future__ import annotations

CSS = r"""
<style>
:root {
  --iv-primary: #5146E5;
  --iv-secondary: #8067F5;
  --iv-accent: #20BFA9;
  --iv-bg: #F7F8FC;
  --iv-card: #FFFFFF;
  --iv-text: #202438;
  --iv-muted: #747B91;
  --iv-border: #E9EAF2;
  --iv-shadow: 0 12px 38px rgba(32, 36, 56, 0.06), 0 2px 8px rgba(32, 36, 56, 0.03);
  --iv-shadow-hover: 0 18px 48px rgba(81, 70, 229, 0.12), 0 4px 14px rgba(32, 36, 56, 0.05);
  --iv-radius: 20px;
}

/* Hide default Streamlit chrome for an app-like experience */
#MainMenu, footer, header[data-testid="stHeader"], .stDeployButton,
div[data-testid="stToolbar"], div[data-testid="stDecoration"] { display: none !important; }

html, body, [class*="css"] { font-family: 'Inter', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }

body {
  background: var(--iv-bg) !important;
  color: var(--iv-text) !important;
  -webkit-font-smoothing: antialiased;
}

.stApp {
  background: var(--iv-bg) !important;
}

.block-container {
  max-width: 1120px !important;
  padding-top: 0rem !important;
  padding-bottom: 4rem !important;
  padding-left: 2rem !important;
  padding-right: 2rem !important;
}

@media (max-width: 640px) {
  .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
}

/* Font import */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

/* ----- Header ----- */
.iv-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 1.1rem 0 1rem 0; gap: 1rem; flex-wrap: wrap;
  border-bottom: 1px solid var(--iv-border);
  margin-bottom: 2.4rem;
}
.iv-brand { display: flex; align-items: center; gap: 0.7rem; text-decoration: none; }
.iv-brand-name {
  font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
  font-size: 1.32rem; font-weight: 800; letter-spacing: -0.03em;
  color: var(--iv-text);
}
.iv-brand-name span { color: var(--iv-primary); }
.iv-nav { display: flex; align-items: center; gap: 0.35rem; flex-wrap: wrap; }
.iv-nav-link {
  border: none; background: transparent; cursor: pointer;
  font-size: 0.92rem; font-weight: 600; color: var(--iv-muted);
  padding: 0.55rem 0.9rem; border-radius: 10px; text-decoration: none;
  transition: all 0.18s ease;
}
.iv-nav-link:hover { color: var(--iv-primary); background: rgba(81,70,229,0.07); }
.iv-nav-link.active { color: var(--iv-primary); background: rgba(81,70,229,0.1); }
.iv-nav-cta {
  background: var(--iv-primary) !important; color: #fff !important;
  box-shadow: 0 6px 18px rgba(81,70,229,0.25);
}
.iv-nav-cta:hover { background: #4338d4 !important; transform: translateY(-1px); }

/* ----- Hero ----- */
.iv-hero { text-align: center; padding: 3.4rem 1rem 2.6rem; position: relative; }
.iv-hero::before {
  content: ""; position: absolute; inset: 0;
  background: radial-gradient(ellipse 60% 70% at 50% 0%, rgba(128,103,245,0.10), transparent 70%);
  pointer-events: none; z-index: 0;
}
.iv-hero * { position: relative; z-index: 1; }
.iv-eyebrow {
  display: inline-flex; align-items: center; gap: 0.5rem;
  font-size: 0.78rem; font-weight: 700; letter-spacing: 0.09em; text-transform: uppercase;
  color: var(--iv-primary); background: rgba(81,70,229,0.08);
  padding: 0.45rem 0.9rem; border-radius: 999px; margin-bottom: 1.4rem;
}
.iv-eyebrow-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--iv-accent); }
.iv-hero h1 {
  font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
  font-size: clamp(2.3rem, 5.2vw, 3.7rem);
  font-weight: 800; line-height: 1.1; letter-spacing: -0.04em;
  margin: 0 auto 1.2rem; max-width: 820px; color: var(--iv-text);
}
.iv-hero h1 em {
  font-style: normal;
  background: linear-gradient(100deg, var(--iv-primary), var(--iv-secondary) 55%, var(--iv-accent));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.iv-hero p {
  font-size: 1.08rem; line-height: 1.7; color: var(--iv-muted);
  max-width: 640px; margin: 0 auto 2rem;
}
.iv-hero-buttons { display: flex; gap: 0.8rem; justify-content: center; flex-wrap: wrap; }

/* ----- Buttons ----- */
div.stButton > button, div.stDownloadButton > button {
  border-radius: 12px !important; border: none !important;
  font-family: 'Inter', sans-serif !important; font-weight: 600 !important;
  padding: 0.65rem 1.3rem !important; transition: all 0.18s ease !important;
}
.iv-btn-primary > button {
  background: linear-gradient(100deg, var(--iv-primary), var(--iv-secondary)) !important;
  color: #fff !important; box-shadow: 0 8px 22px rgba(81,70,229,0.24) !important;
}
.iv-btn-primary > button:hover { transform: translateY(-2px); box-shadow: 0 12px 28px rgba(81,70,229,0.32) !important; }
.iv-btn-ghost > button {
  background: #fff !important; color: var(--iv-primary) !important;
  border: 1.5px solid var(--iv-border) !important; box-shadow: none !important;
}
.iv-btn-ghost > button:hover { border-color: var(--iv-primary) !important; transform: translateY(-2px); }

/* ----- Stat cards ----- */
.iv-stats {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem;
  max-width: 760px; margin: 2.8rem auto 0;
}
.iv-stat {
  background: var(--iv-card); border: 1px solid var(--iv-border);
  border-radius: 16px; padding: 1.3rem 1rem; text-align: center;
  box-shadow: var(--iv-shadow);
}
.iv-stat-value {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.9rem; font-weight: 800;
  color: var(--iv-primary); letter-spacing: -0.03em; line-height: 1;
}
.iv-stat-label { font-size: 0.82rem; color: var(--iv-muted); margin-top: 0.5rem; font-weight: 500; }

/* ----- Section headings ----- */
.iv-section-head { margin: 3.2rem 0 1.4rem; }
.iv-section-kicker {
  font-size: 0.76rem; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase;
  color: var(--iv-accent); margin-bottom: 0.5rem;
}
.iv-section-title {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.75rem; font-weight: 800;
  letter-spacing: -0.03em; margin: 0; color: var(--iv-text);
}
.iv-section-sub { color: var(--iv-muted); font-size: 0.98rem; margin-top: 0.4rem; }

/* ----- Cards ----- */
.iv-card {
  background: var(--iv-card); border: 1px solid var(--iv-border);
  border-radius: var(--iv-radius); box-shadow: var(--iv-shadow);
  padding: 1.8rem;
}
.iv-form-card { max-width: 820px; margin: 0 auto; }
.iv-card-title {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.5rem; font-weight: 800;
  letter-spacing: -0.03em; margin: 0 0 0.35rem;
}
.iv-card-sub { color: var(--iv-muted); font-size: 0.95rem; margin-bottom: 1.5rem; }

/* ----- Idea cards ----- */
.iv-feed { display: flex; flex-direction: column; gap: 1.25rem; max-width: 820px; margin: 0 auto; }
.iv-idea {
  background: var(--iv-card); border: 1px solid var(--iv-border);
  border-radius: var(--iv-radius); padding: 1.6rem 1.7rem;
  box-shadow: var(--iv-shadow); transition: all 0.2s ease;
}
.iv-idea:hover { box-shadow: var(--iv-shadow-hover); transform: translateY(-2px); border-color: #dedcf6; }
.iv-idea-header { display: flex; align-items: center; gap: 0.85rem; margin-bottom: 1.15rem; }
.iv-avatar {
  width: 42px; height: 42px; flex: 0 0 42px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 0.9rem;
  color: #fff; background: linear-gradient(135deg, var(--iv-primary), var(--iv-secondary));
  box-shadow: 0 4px 12px rgba(81,70,229,0.22);
}
.iv-author { font-weight: 700; font-size: 0.98rem; color: var(--iv-text); line-height: 1.2; }
.iv-date { font-size: 0.79rem; color: var(--iv-muted); margin-top: 0.2rem; }
.iv-idea-body {
  font-size: 0.98rem; line-height: 1.7; color: #2e3348; word-wrap: break-word;
}
.iv-idea-body p { margin: 0 0 0.7rem; }
.iv-idea-body p:last-child { margin-bottom: 0; }
.iv-idea-body h1, .iv-idea-body h2, .iv-idea-body h3 { font-weight: 800; line-height: 1.3; margin: 0.9rem 0 0.5rem; }
.iv-idea-body h1 { font-size: 1.35rem; }
.iv-idea-body h2 { font-size: 1.2rem; }
.iv-idea-body h3 { font-size: 1.08rem; }
.iv-idea-body ul, .iv-idea-body ol { margin: 0.5rem 0 0.8rem; padding-left: 1.4rem; }
.iv-idea-body li { margin-bottom: 0.25rem; }
.iv-idea-body a { color: var(--iv-primary); text-decoration: underline; }
.iv-idea-body blockquote {
  border-left: 3px solid var(--iv-secondary); margin: 0.7rem 0; padding-left: 0.9rem;
  color: var(--iv-muted); font-style: italic;
}
.iv-idea-body pre { background: #F4F5FA; padding: 0.8rem; border-radius: 10px; overflow-x: auto; }
.iv-idea-body code { font-family: ui-monospace, monospace; font-size: 0.9em; }

.iv-ai {
  margin-top: 1.2rem; padding: 1rem 1.1rem; border-radius: 14px;
  background: linear-gradient(135deg, rgba(81,70,229,0.055), rgba(32,191,169,0.055));
  border: 1px solid rgba(81,70,229,0.12);
}
.iv-ai-label {
  display: flex; align-items: center; gap: 0.45rem;
  font-size: 0.73rem; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase;
  color: var(--iv-primary); margin-bottom: 0.55rem;
}
.iv-ai-text { font-size: 0.93rem; line-height: 1.65; color: #3c4258; white-space: pre-line; }
.iv-ai-pending { color: var(--iv-muted); font-style: italic; font-size: 0.9rem; }

.iv-idea-footer {
  display: flex; align-items: center; gap: 0.6rem; flex-wrap: wrap;
  border-top: 1px solid var(--iv-border); margin-top: 1.3rem; padding-top: 1.1rem;
}
.iv-idea-footer .stButton > button { padding: 0.4rem 0.85rem !important; font-size: 0.86rem !important; }
.iv-like-btn > button {
  background: #fff !important; color: var(--iv-muted) !important;
  border: 1.5px solid var(--iv-border) !important; box-shadow: none !important;
}
.iv-like-btn > button:hover { border-color: var(--iv-primary) !important; color: var(--iv-primary) !important; }
.iv-like-active > button {
  background: rgba(81,70,229,0.1) !important; color: var(--iv-primary) !important;
  border-color: var(--iv-primary) !important;
}
.iv-like-count { font-size: 0.86rem; color: var(--iv-muted); font-weight: 600; }
.iv-share-btn > button {
  background: transparent !important; color: var(--iv-muted) !important;
  border: 1.5px solid transparent !important; box-shadow: none !important;
}
.iv-share-btn > button:hover { color: var(--iv-primary) !important; background: rgba(81,70,229,0.06) !important; }
.iv-regenerate > button {
  background: transparent !important; color: var(--iv-secondary) !important;
  border: 1px solid var(--iv-border) !important; box-shadow: none !important; font-size: 0.82rem !important;
}

/* ----- Form inputs ----- */
div[data-testid="stTextInput"] > div > input,
div[data-testid="stTextArea"] textarea {
  border-radius: 12px !important; border: 1.5px solid var(--iv-border) !important;
  padding: 0.7rem 0.9rem !important; font-size: 0.96rem !important;
  transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
  background: #fff !important;
}
div[data-testid="stTextInput"] > div > input:focus,
div[data-testid="stTextArea"] textarea:focus {
  border-color: var(--iv-primary) !important; box-shadow: 0 0 0 4px rgba(81,70,229,0.1) !important;
}
.iv-field-label { font-weight: 700; font-size: 0.9rem; color: var(--iv-text); margin-bottom: 0.4rem; }
.iv-char-count { font-size: 0.78rem; color: var(--iv-muted); text-align: right; margin-top: 0.25rem; }
.iv-char-count.over { color: #d6455d !important; font-weight: 700; }

/* Quill editor wrapper */
.iv-editor .ql-toolbar.ql-snow {
  border: 1.5px solid var(--iv-border) !important; border-radius: 12px 12px 0 0 !important;
  background: #fbfbfe !important; padding: 0.55rem 0.7rem !important;
}
.iv-editor .ql-container.ql-snow {
  border: 1.5px solid var(--iv-border) !important; border-top: none !important;
  border-radius: 0 0 12px 12px !important; font-family: 'Inter', sans-serif !important;
  font-size: 0.96rem !important; min-height: 190px !important;
}
.iv-editor .ql-editor { min-height: 190px !important; line-height: 1.65 !important; }
.iv-editor .ql-editor.ql-blank::before { color: #a7adbd !important; font-style: normal !important; }

/* ----- Flash / alerts ----- */
.iv-notice {
  border-radius: 12px; padding: 0.85rem 1.05rem; font-size: 0.92rem;
  margin-bottom: 1.1rem; line-height: 1.5; border: 1px solid;
}
.iv-notice.success { background: #eefaf6; border-color: #bfe9dd; color: #157a67; }
.iv-notice.error { background: #fef0f2; border-color: #f4c7cf; color: #b13047; }
.iv-notice.warning { background: #fff8e9; border-color: #f3dfb0; color: #9a6b12; }
.iv-notice.info { background: #f0f1fd; border-color: #d6d3fa; color: #4538c4; }

/* ----- Empty state ----- */
.iv-empty {
  text-align: center; padding: 3rem 1.5rem; border: 1px dashed var(--iv-border);
  border-radius: var(--iv-radius); background: #fff;
}
.iv-empty-icon {
  width: 56px; height: 56px; margin: 0 auto 1rem; border-radius: 16px;
  display: flex; align-items: center; justify-content: center;
  background: rgba(81,70,229,0.08); color: var(--iv-primary); font-size: 1.6rem;
}
.iv-empty h3 { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.2rem; margin: 0 0 0.4rem; }
.iv-empty p { color: var(--iv-muted); margin: 0; }

/* ----- Footer ----- */
.iv-footer {
  margin-top: 4rem; padding-top: 1.6rem; border-top: 1px solid var(--iv-border);
  text-align: center; color: var(--iv-muted); font-size: 0.86rem;
}
.iv-footer strong { color: var(--iv-primary); font-family: 'Plus Jakarta Sans', sans-serif; }

/* ----- About ----- */
.iv-about { max-width: 760px; margin: 0 auto; }
.iv-about p { color: var(--iv-muted); line-height: 1.75; font-size: 1rem; }
.iv-about h3 { font-family: 'Plus Jakarta Sans', sans-serif; margin-top: 1.6rem; font-size: 1.1rem; }

/* ----- Misc ----- */
.iv-center { display: flex; justify-content: center; }
.iv-muted { color: var(--iv-muted); }
.iv-spacer-sm { height: 0.7rem; }
.iv-spacer { height: 1.4rem; }
.iv-divider { height: 1px; background: var(--iv-border); margin: 1.4rem 0; border: none; }
.iv-sort-row { display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; margin-bottom: 1.2rem; }
.iv-sort-label { font-size: 0.9rem; font-weight: 700; color: var(--iv-muted); }

/* Config warning banner */
.iv-config {
  border: 1px solid #f3dfb0; background: #fffaf0; color: #8a6414;
  border-radius: 14px; padding: 1rem 1.2rem; font-size: 0.9rem; line-height: 1.6;
  margin-bottom: 1.5rem;
}
.iv-config code { background: #fff2d6; padding: 0.1rem 0.35rem; border-radius: 5px; font-size: 0.86em; }

@media (max-width: 640px) {
  .iv-header { flex-direction: column; align-items: flex-start; }
  .iv-nav { width: 100%; }
  .iv-nav-link { padding: 0.45rem 0.65rem; font-size: 0.85rem; }
  .iv-stats { grid-template-columns: 1fr; gap: 0.7rem; }
  .iv-stat { padding: 1rem; }
  .iv-hero { padding: 2rem 0.5rem 1.5rem; }
  .iv-hero h1 { font-size: 2.1rem; }
  .iv-idea { padding: 1.2rem; }
  .iv-card { padding: 1.25rem; }
}
</style>
"""


def inject_css() -> None:
    try:
        import streamlit as st

        st.markdown(CSS, unsafe_allow_html=True)
    except Exception:
        pass
