"""Global premium CSS for IdeaVerse — industry-grade design system."""

from __future__ import annotations

CSS = r"""
<style>
:root {
  --iv-primary: #5146E5;
  --iv-primary-hover: #4338d4;
  --iv-secondary: #8067F5;
  --iv-accent: #20BFA9;
  --iv-bg: #F7F8FC;
  --iv-card: #FFFFFF;
  --iv-text: #1F2438;
  --iv-muted: #747B91;
  --iv-border: #E9EAF2;
  --iv-shadow: 0 10px 30px rgba(32, 36, 56, 0.06);
  --iv-shadow-hover: 0 20px 50px rgba(81, 70, 229, 0.16);
  --iv-radius: 16px;
  --iv-radius-sm: 10px;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header[data-testid="stHeader"], .stDeployButton,
div[data-testid="stToolbar"], div[data-testid="stDecoration"] { display: none !important; }

html, body { font-family: 'Inter', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }

body { background: var(--iv-bg) !important; color: var(--iv-text) !important; }

.stApp { background: var(--iv-bg) !important; }

.block-container {
  max-width: 1080px !important;
  padding-top: 0rem !important;
  padding-bottom: 5rem !important;
  padding-left: 2rem !important;
  padding-right: 2rem !important;
}

@media (max-width: 640px) {
  .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
}

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

/* ----- Header ----- */
.iv-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 1.1rem 0 1rem 0; gap: 1rem; flex-wrap: wrap;
  border-bottom: 1px solid var(--iv-border);
  margin-bottom: 3rem;
}
.iv-brand { display: flex; align-items: center; gap: 0.75rem; text-decoration: none; }
.iv-brand-name {
  font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
  font-size: 1.35rem; font-weight: 800; letter-spacing: -0.04em; color: var(--iv-text);
}
.iv-brand-name span { color: var(--iv-primary); }
.iv-nav { display: flex; align-items: center; gap: 0.3rem; flex-wrap: wrap; }
.iv-nav-link {
  display: inline-flex; align-items: center; gap: 0.4rem;
  border: none; background: transparent; cursor: pointer;
  font-size: 0.9rem; font-weight: 700; color: var(--iv-muted);
  padding: 0.55rem 1rem; border-radius: var(--iv-radius-sm); text-decoration: none;
  transition: all 0.18s ease; white-space: nowrap;
}
.iv-nav-link:hover { color: var(--iv-primary); background: rgba(81,70,229,0.07); }
.iv-nav-link.active { color: var(--iv-primary); background: rgba(81,70,229,0.12); }
.iv-nav-cta {
  background: linear-gradient(100deg, var(--iv-primary), var(--iv-secondary)) !important;
  color: #fff !important;
  box-shadow: 0 8px 22px rgba(81,70,229,0.26) !important;
}
.iv-nav-cta:hover { transform: translateY(-2px); box-shadow: 0 12px 28px rgba(81,70,229,0.34) !important; }

/* ----- Buttons ----- */
div[data-testid="stBaseButton-primary"],
div[data-testid="stBaseButton-secondary"],
div[data-testid="stBaseButton-tertiary"] {
  border-radius: var(--iv-radius-sm) !important;
  font-family: 'Inter', sans-serif !important;
  font-weight: 700 !important;
  font-size: 0.9rem !important;
  transition: all 0.18s ease !important;
}
div[data-testid="stBaseButton-primary"] > button,
div[data-testid="stBaseButton-primary"] button {
  background: linear-gradient(100deg, var(--iv-primary), var(--iv-secondary)) !important;
  color: #fff !important; border: none !important;
  box-shadow: 0 8px 22px rgba(81,70,229,0.24) !important;
}
div[data-testid="stBaseButton-primary"] > button:hover,
div[data-testid="stBaseButton-primary"] button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 12px 28px rgba(81,70,229,0.34) !important;
}
div[data-testid="stBaseButton-secondary"] > button,
div[data-testid="stBaseButton-secondary"] button {
  background: #fff !important; color: var(--iv-text) !important;
  border: 1.5px solid var(--iv-border) !important; box-shadow: none !important;
}
div[data-testid="stBaseButton-secondary"] > button:hover {
  border-color: var(--iv-primary) !important;
  color: var(--iv-primary) !important; transform: translateY(-2px) !important;
}

/* Scoped card buttons */
.iv-like-wrap.iv-like-on + div[data-testid="stBaseButton-secondary"] > button,
.iv-like-wrap.iv-like-on + div[data-testid="stBaseButton-secondary"] button {
  background: rgba(81,70,229,0.1) !important;
  color: var(--iv-primary) !important;
  border: 1.5px solid var(--iv-primary) !important;
}
.iv-like-wrap.iv-like-off + div[data-testid="stBaseButton-secondary"] > button,
.iv-like-wrap.iv-like-off + div[data-testid="stBaseButton-secondary"] button {
  background: #fff !important; color: var(--iv-muted) !important;
  border: 1.5px solid var(--iv-border) !important;
}
.iv-share-wrap + div[data-testid="stBaseButton-secondary"] > button,
.iv-regen-wrap + div[data-testid="stBaseButton-secondary"] > button {
  background: #fff !important; color: var(--iv-muted) !important;
  border: 1.5px solid var(--iv-border) !important; box-shadow: none !important;
}
.iv-share-wrap + div[data-testid="stBaseButton-secondary"] > button:hover,
.iv-regen-wrap + div[data-testid="stBaseButton-secondary"] > button:hover {
  border-color: var(--iv-primary) !important;
  color: var(--iv-primary) !important;
}

/* ----- Hero ----- */
.iv-hero {
  text-align: center; padding: 4rem 1rem 3rem; position: relative; overflow: hidden;
}
.iv-hero::before {
  content: ""; position: absolute; inset: 0;
  background: radial-gradient(ellipse 70% 80% at 50% -10%, rgba(128,103,245,0.12), transparent 60%);
  pointer-events: none; z-index: 0;
}
.iv-hero::after {
  content: ""; position: absolute; top: -10%; left: 50%; width: 400px; height: 400px;
  background: radial-gradient(circle, rgba(81,70,229,0.08), transparent 70%);
  transform: translateX(-50%); pointer-events: none; z-index: 0; border-radius: 50%;
}
.iv-hero * { position: relative; z-index: 1; }
.iv-eyebrow {
  display: inline-flex; align-items: center; gap: 0.5rem;
  font-size: 0.75rem; font-weight: 800; letter-spacing: 0.14em; text-transform: uppercase;
  color: var(--iv-primary); background: rgba(81,70,229,0.08);
  padding: 0.4rem 1rem; border-radius: 999px; margin-bottom: 1.25rem;
}
.iv-eyebrow-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--iv-accent); }
.iv-hero h1 {
  font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
  font-size: clamp(2.4rem, 5vw, 4rem);
  font-weight: 800; line-height: 1.05; letter-spacing: -0.05em;
  margin: 0 auto 1.25rem; max-width: 820px; color: var(--iv-text);
}
.iv-hero h1 em {
  font-style: normal;
  background: linear-gradient(100deg, var(--iv-primary), var(--iv-secondary) 55%, var(--iv-accent));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.iv-hero p {
  font-size: 1.1rem; line-height: 1.75; color: var(--iv-muted);
  max-width: 620px; margin: 0 auto 2.2rem;
}
.iv-hero-buttons { display: flex; gap: 0.9rem; justify-content: center; flex-wrap: wrap; }
.iv-hero-btn {
  display: inline-flex; align-items: center; justify-content: center;
  padding: 0.85rem 1.9rem; border-radius: 12px; font-weight: 800; font-size: 0.95rem;
  text-decoration: none; transition: all 0.18s ease;
}
.iv-hero-btn-primary {
  background: linear-gradient(100deg, var(--iv-primary), var(--iv-secondary));
  color: #fff; box-shadow: 0 10px 26px rgba(81,70,229,0.28);
}
.iv-hero-btn-primary:hover { transform: translateY(-3px); box-shadow: 0 14px 32px rgba(81,70,229,0.38); color: #fff; }
.iv-hero-btn-ghost { background: #fff; color: var(--iv-primary); border: 1.5px solid var(--iv-border); }
.iv-hero-btn-ghost:hover { border-color: var(--iv-primary); transform: translateY(-3px); background: rgba(81,70,229,0.04); }

/* ----- Stat cards ----- */
.iv-stats {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem;
  max-width: 720px; margin: 3rem auto 0;
}
.iv-stat {
  background: var(--iv-card); border: 1px solid var(--iv-border);
  border-radius: var(--iv-radius); padding: 1.4rem 1.1rem; text-align: center;
  box-shadow: var(--iv-shadow); transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.iv-stat:hover { transform: translateY(-2px); box-shadow: var(--iv-shadow-hover); }
.iv-stat-value {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 2.1rem; font-weight: 800;
  color: var(--iv-primary); letter-spacing: -0.03em; line-height: 1;
}
.iv-stat-label { font-size: 0.82rem; color: var(--iv-muted); margin-top: 0.5rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }

/* ----- Section headings ----- */
.iv-section-head { margin: 3.6rem 0 1.5rem; }
.iv-section-kicker {
  font-size: 0.75rem; font-weight: 800; letter-spacing: 0.14em; text-transform: uppercase;
  color: var(--iv-accent); margin-bottom: 0.5rem;
}
.iv-section-title {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.85rem; font-weight: 800;
  letter-spacing: -0.03em; margin: 0; color: var(--iv-text);
}
.iv-section-sub { color: var(--iv-muted); font-size: 1rem; margin-top: 0.45rem; }

/* ----- Cards ----- */
.iv-card {
  background: var(--iv-card); border: 1px solid var(--iv-border);
  border-radius: var(--iv-radius); box-shadow: var(--iv-shadow);
  padding: 2.2rem; max-width: 800px; margin: 0 auto;
}
.iv-card-title {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.55rem; font-weight: 800;
  letter-spacing: -0.03em; margin: 0 0 0.45rem;
}
.iv-card-sub { color: var(--iv-muted); font-size: 0.95rem; margin-bottom: 1.7rem; }

/* ----- Idea cards (premium feed) ----- */
.iv-feed { display: flex; flex-direction: column; gap: 1.3rem; max-width: 800px; margin: 0 auto; }
.iv-idea {
  background: var(--iv-card); border: 1px solid var(--iv-border);
  border-radius: var(--iv-radius); padding: 1.8rem 1.9rem;
  box-shadow: var(--iv-shadow); transition: all 0.22s ease;
  position: relative;
}
.iv-idea:hover {
  box-shadow: var(--iv-shadow-hover);
  transform: translateY(-4px);
  border-color: #dedcf6;
}
.iv-idea::before {
  content: ""; position: absolute; inset: 0; border-radius: var(--iv-radius);
  padding: 2px; background: linear-gradient(100deg, var(--iv-primary), var(--iv-accent));
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: destination-out; mask-composite: exclude;
  pointer-events: none; opacity: 0; transition: opacity 0.22s ease;
}
.iv-idea:hover::before { opacity: 1; }
.iv-idea-header { display: flex; align-items: center; gap: 0.95rem; margin-bottom: 1.2rem; }
.iv-avatar {
  width: 46px; height: 46px; flex: 0 0 46px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 0.95rem;
  color: #fff; background: linear-gradient(135deg, var(--iv-primary), var(--iv-secondary));
  box-shadow: 0 8px 18px rgba(81,70,229,0.26);
}
.iv-author { font-weight: 800; font-size: 1rem; color: var(--iv-text); line-height: 1.3; }
.iv-date { font-size: 0.78rem; color: var(--iv-muted); margin-top: 0.2rem; display:block; }
.iv-idea-body {
  font-size: 0.98rem; line-height: 1.75; color: #2e3348; word-wrap: break-word;
}
.iv-idea-body p { margin: 0 0 0.8rem; }
.iv-idea-body p:last-child { margin-bottom: 0; }
/* Show more/less clamp */
.iv-idea-body.iv-clamped {
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.iv-idea-body h1, .iv-idea-body h2, .iv-idea-body h3 { font-weight: 800; line-height: 1.3; margin: 1rem 0 0.55rem; }
.iv-idea-body h1 { font-size: 1.3rem; }
.iv-idea-body h2 { font-size: 1.18rem; }
.iv-idea-body h3 { font-size: 1.05rem; }
.iv-idea-body ul, .iv-idea-body ol { margin: 0.5rem 0 0.85rem; padding-left: 1.6rem; }
.iv-idea-body li { margin-bottom: 0.3rem; }
.iv-idea-body a { color: var(--iv-primary); text-decoration: underline; }
.iv-idea-body blockquote {
  border-left: 3px solid var(--iv-secondary); margin: 0.8rem 0; padding-left: 1.1rem;
  color: var(--iv-muted); font-style: italic;
}
.iv-idea-body pre { background: #F4F5FA; padding: 0.9rem; border-radius: 10px; overflow-x: auto; }
.iv-idea-body code { font-family: ui-monospace, monospace; font-size: 0.9em; }

.iv-ai {
  margin-top: 1.3rem; padding: 1.1rem 1.2rem; border-radius: var(--iv-radius-sm);
  background: linear-gradient(135deg, rgba(81,70,229,0.06), rgba(32,191,169,0.06));
  border: 1px solid rgba(81,70,229,0.12);
}
.iv-ai-label {
  display: flex; align-items: center; gap: 0.5rem;
  font-size: 0.72rem; font-weight: 800; letter-spacing: 0.14em; text-transform: uppercase;
  color: var(--iv-primary); margin-bottom: 0.65rem;
}
.iv-ai-text { font-size: 0.92rem; line-height: 1.75; color: #3c4258; white-space: pre-line; }
.iv-ai-pending { color: var(--iv-muted); font-style: italic; font-size: 0.9rem; }

.iv-idea-footer {
  display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap;
  border-top: 1px solid var(--iv-border); margin-top: 1.5rem; padding-top: 1.3rem;
}
.iv-like-count { font-size: 0.88rem; color: var(--iv-muted); font-weight: 800; }

/* ----- Form inputs ----- */
div[data-testid="stTextInput"] > div > input,
div[data-testid="stTextArea"] textarea {
  border-radius: var(--iv-radius-sm) !important; border: 1.5px solid var(--iv-border) !important;
  padding: 0.8rem 1rem !important; font-size: 0.96rem !important;
  transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
  background: #fff !important; color: var(--iv-text) !important;
}
div[data-testid="stTextInput"] > div > input:focus,
div[data-testid="stTextArea"] textarea:focus {
  border-color: var(--iv-primary) !important; box-shadow: 0 0 0 4px rgba(81,70,229,0.1) !important;
}
.iv-field-label {
  font-weight: 800; font-size: 0.9rem; color: var(--iv-text);
  margin-bottom: 0.5rem; letter-spacing: 0.02em;
}
.iv-char-count { font-size: 0.78rem; color: var(--iv-muted); text-align: right; margin-top: 0.3rem; }
.iv-char-count.over { color: #d6455d !important; font-weight: 800; }

/* Quill editor wrapper */
.iv-editor { min-height: 220px; border-radius: var(--iv-radius-sm); border: 1.5px solid var(--iv-border); overflow: hidden; }

/* ----- Flash / alerts ----- */
.iv-notice {
  border-radius: 12px; padding: 0.95rem 1.15rem; font-size: 0.92rem;
  margin-bottom: 1.3rem; line-height: 1.6; border: 1px solid;
}
.iv-notice.success { background: #eefaf6; border-color: #bfe9dd; color: #157a67; }
.iv-notice.error { background: #fef0f2; border-color: #f4c7cf; color: #b13047; }
.iv-notice.warning { background: #fff8e9; border-color: #f3dfb0; color: #9a6b12; }
.iv-notice.info { background: #f0f1fd; border-color: #d6d3fa; color: #4538c4; }

/* ----- Empty state ----- */
.iv-empty {
  text-align: center; padding: 3.5rem 1.5rem; border: 1px dashed var(--iv-border);
  border-radius: var(--iv-radius); background: #fff;
}
.iv-empty-icon {
  width: 64px; height: 64px; margin: 0 auto 1.1rem; border-radius: 18px;
  display: flex; align-items: center; justify-content: center;
  background: rgba(81,70,229,0.08); color: var(--iv-primary); font-size: 1.8rem;
}
.iv-empty h3 { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.35rem; margin: 0 0 0.5rem; }
.iv-empty p { color: var(--iv-muted); margin: 0; font-size: 1rem; }

/* ----- Footer ----- */
.iv-footer {
  margin-top: 4.5rem; padding-top: 1.8rem; border-top: 1px solid var(--iv-border);
  text-align: center; color: var(--iv-muted); font-size: 0.88rem;
}
.iv-footer strong { color: var(--iv-primary); font-family: 'Plus Jakarta Sans', sans-serif; }

/* ----- About ----- */
.iv-about { max-width: 760px; margin: 0 auto; }
.iv-about p { color: var(--iv-muted); line-height: 1.85; font-size: 1.02rem; }
.iv-about h3 { font-family: 'Plus Jakarta Sans', sans-serif; margin-top: 1.8rem; font-size: 1.15rem; color: var(--iv-text); }

/* ----- Misc ----- */
.iv-center { display: flex; justify-content: center; }
.iv-muted { color: var(--iv-muted); }
.iv-spacer-sm { height: 0.7rem; }
.iv-spacer { height: 1.5rem; }
.iv-divider { height: 1px; background: var(--iv-border); margin: 1.6rem 0; border: none; }
.iv-sort-label { font-size: 0.9rem; font-weight: 800; color: var(--iv-muted); }

/* Config warning banner */
.iv-config {
  border: 1px solid #f3dfb0; background: #fffaf0; color: #8a6414;
  border-radius: 14px; padding: 1.15rem 1.35rem; font-size: 0.93rem; line-height: 1.75;
  margin-bottom: 1.6rem;
}
.iv-config code { background: #fff2d6; padding: 0.1rem 0.4rem; border-radius: 5px; font-size: 0.86em; }

@media (max-width: 640px) {
  .iv-header { flex-direction: column; align-items: flex-start; }
  .iv-nav { width: 100%; }
  .iv-nav-link { padding: 0.5rem 0.8rem; font-size: 0.88rem; }
  .iv-stats { grid-template-columns: 1fr; gap: 0.8rem; }
  .iv-stat { padding: 1.2rem; }
  .iv-hero { padding: 2.5rem 0.6rem 1.6rem; }
  .iv-hero h1 { font-size: 2.2rem; }
  .iv-idea { padding: 1.4rem; }
  .iv-card { padding: 1.5rem; }
}
</style>
"""


def inject_css() -> None:
    try:
        import streamlit as st

        st.markdown(CSS, unsafe_allow_html=True)
    except Exception:
        pass
