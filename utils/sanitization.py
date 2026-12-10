"""HTML sanitization and plain-text extraction for IdeaVerse.

Security goals:
- Prevent stored XSS.
- Allow a small, safe subset of rich-text formatting.
- Normalize links.
"""

from __future__ import annotations

import html
import re
from typing import Iterable
from urllib.parse import urlparse

try:
    import bleach
    from bleach.css_sanitizer import CSSSanitizer  # type: ignore
except Exception:  # pragma: no cover
    bleach = None  # type: ignore
    CSSSanitizer = None  # type: ignore

try:
    from bs4 import BeautifulSoup
except Exception:  # pragma: no cover
    BeautifulSoup = None  # type: ignore


ALLOWED_TAGS: list[str] = [
    "p",
    "br",
    "strong",
    "b",
    "em",
    "i",
    "u",
    "s",
    "blockquote",
    "ul",
    "ol",
    "li",
    "h1",
    "h2",
    "h3",
    "h4",
    "a",
    "span",
    "pre",
    "code",
]

ALLOWED_ATTRIBUTES: dict[str, list[str]] = {
    "a": ["href", "title", "target", "rel"],
    "span": [],
    "p": [],
    "h1": [],
    "h2": [],
    "h3": [],
    "h4": [],
}

ALLOWED_PROTOCOLS: list[str] = ["http", "https", "mailto"]

_EMPTY_HTML_RE = re.compile(r"^(<p>\s*(<br\s*/?>)?\s*</p>\s*)+$", re.IGNORECASE)
_MULTI_WS_RE = re.compile(r"[ \t]+")
_MULTI_NL_RE = re.compile(r"\n{3,}")


def _is_safe_url(value: str) -> bool:
    if not value:
        return False
    parsed = urlparse(value.strip())
    if parsed.scheme.lower() not in {"http", "https", "mailto"}:
        return False
    if parsed.scheme.lower() in {"http", "https"} and not parsed.netloc:
        return False
    return True


def _set_link_attrs(attrs: dict, new: bool = False) -> dict:
    href = attrs.get("href", "")
    if not _is_safe_url(href):
        attrs.pop("href", None)
        attrs.pop("target", None)
        attrs.pop("rel", None)
        return attrs
    attrs["target"] = "_blank"
    # Prevent tabnabbing; nofollow for user-generated links.
    rel = "noopener noreferrer nofollow ugc"
    attrs["rel"] = rel
    # Strip anything unexpected
    return {k: v for k, v in attrs.items() if k in ALLOWED_ATTRIBUTES.get("a", [])}


def sanitize_rich_text(raw_html: str) -> str:
    """Return sanitized HTML safe for storage and rendering."""
    raw = (raw_html or "").strip()
    if not raw:
        return ""

    if bleach is None:
        # Conservative fallback: escape everything (no rich text) rather than risking XSS.
        escaped = html.escape(raw)
        return f"<p>{escaped}</p>"

    cleaner = bleach.Cleaner(
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True,
        strip_comments=True,
    )
    cleaned = cleaner.clean(raw)

    # Post-process links for safe attributes.
    if BeautifulSoup is not None:
        soup = BeautifulSoup(cleaned, "html.parser")
        for a in soup.find_all("a"):
            href = a.get("href", "")
            if not _is_safe_url(href):
                # unwrap unsafe link but keep text
                a.replace_with(a.get_text(" ", strip=False))
                continue
            a["target"] = "_blank"
            a["rel"] = "noopener noreferrer nofollow ugc"
            # drop any other attrs
            for attr in list(a.attrs.keys()):
                if attr not in {"href", "target", "rel", "title"}:
                    del a.attrs[attr]
        # Remove empty tags (except br)
        for tag in soup.find_all():
            if tag.name == "br":
                continue
            if tag.name == "a":
                continue
            if not tag.get_text(strip=True) and not tag.find("br") and not tag.find("img"):
                # keep empty paragraphs only if they are meaningful? no
                tag.decompose()
        cleaned = str(soup).strip()
    else:
        # If bs4 missing, still ensure link protocols were enforced by bleach.
        cleaned = cleaned.strip()

    if not cleaned or _EMPTY_HTML_RE.match(cleaned):
        return ""
    return cleaned


def html_to_plain_text(safe_html: str) -> str:
    """Extract readable plain text from sanitized HTML."""
    if not safe_html:
        return ""
    if BeautifulSoup is None:
        # Fallback: crude tag strip
        text = re.sub(r"<br\s*/?>", "\n", safe_html, flags=re.I)
        text = re.sub(r"</(p|div|li|h1|h2|h3|h4|blockquote|pre)>", "\n", text, flags=re.I)
        text = re.sub(r"<[^>]+>", "", text)
        text = html.unescape(text)
    else:
        soup = BeautifulSoup(safe_html, "html.parser")
        # Preserve line breaks
        for br in soup.find_all("br"):
            br.replace_with("\n")
        for tag in soup.find_all(["p", "div", "li", "h1", "h2", "h3", "h4", "blockquote", "pre"]):
            tag.insert_before("\n")
            tag.insert_after("\n")
        text = soup.get_text()
        text = html.unescape(text)

    # Normalize whitespace but keep paragraph breaks
    lines = []
    for raw_line in text.splitlines():
        line = _MULTI_WS_RE.sub(" ", raw_line).strip()
        lines.append(line)
    text = "\n".join(lines)
    text = _MULTI_NL_RE.sub("\n\n", text).strip()
    return text


def escape_text(value: str) -> str:
    return html.escape(value or "", quote=True)
