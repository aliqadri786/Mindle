"""Groq AI integration for IdeaVerse."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any

from config import Settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an intelligent idea analyst. Understand the user's original idea and explain it in approximately 4–5 concise, meaningful lines.

Preserve the author's original intention. Explain the concept in simple language. Highlight potential usefulness or impact when appropriate. Never invent facts or change the fundamental idea. Avoid generic motivational statements. Return clear, readable text in approximately 100 words or fewer."""


@dataclass
class GroqResult:
    ok: bool
    summary: str = ""
    status: str = "failed"  # completed | failed | skipped
    error: str = ""


class GroqService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = None

    @property
    def configured(self) -> bool:
        return bool(self.settings.groq_api_key)

    def _get_client(self):
        if self._client is not None:
            return self._client
        if not self.configured:
            raise RuntimeError("GROQ_API_KEY is not configured.")
        from groq import Groq  # imported lazily so app can start without key

        self._client = Groq(
            api_key=self.settings.groq_api_key,
            timeout=self.settings.groq_timeout_seconds,
            max_retries=0,  # we handle retries ourselves for clarity
        )
        return self._client

    def generate_idea_summary(self, idea_text: str, author_name: str = "") -> GroqResult:
        """Generate an AI perspective for a plain-text idea.

        Never raises for expected API failures; returns a structured result.
        """
        text = (idea_text or "").strip()
        if not text:
            return GroqResult(False, "", "failed", "Idea text is empty.")

        if not self.configured:
            return GroqResult(
                False,
                "",
                "skipped",
                "AI explanation is unavailable because GROQ_API_KEY is not configured.",
            )

        user_prompt = self._build_user_prompt(text, author_name)
        last_error = "AI explanation could not be generated."
        attempts = max(1, self.settings.groq_max_retries + 1)

        for attempt in range(1, attempts + 1):
            try:
                client = self._get_client()
                response = client.chat.completions.create(
                    model=self.settings.groq_model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.4,
                    max_tokens=220,
                    top_p=0.9,
                )
                summary = self._extract_content(response)
                summary = self._normalize_summary(summary)
                if not summary:
                    last_error = "AI returned an empty response."
                    raise ValueError(last_error)
                return GroqResult(True, summary, "completed", "")
            except Exception as exc:  # noqa: BLE001
                last_error = self._friendly_error(exc)
                logger.warning(
                    "Groq summary attempt %s/%s failed: %s",
                    attempt,
                    attempts,
                    exc,
                )
                if attempt < attempts and self._is_retryable(exc):
                    time.sleep(0.8 * attempt)
                    continue
                break

        return GroqResult(False, "", "failed", last_error)

    def _build_user_prompt(self, idea_text: str, author_name: str) -> str:
        author = (author_name or "").strip() or "A community member"
        # Keep prompt grounded in the original idea only.
        return (
            f"Author name: {author}\n\n"
            "Original idea:\n"
            f"{idea_text}\n\n"
            "Task: Explain this idea in approximately 4-5 concise, meaningful lines. "
            "Preserve the original intention and do not add facts that were not stated."
        )

    @staticmethod
    def _extract_content(response: Any) -> str:
        try:
            choices = getattr(response, "choices", None) or []
            if not choices:
                return ""
            message = choices[0].message
            content = getattr(message, "content", "")
            if isinstance(content, str):
                return content
            # Some SDKs may return structured parts
            if isinstance(content, list):
                parts: list[str] = []
                for part in content:
                    if isinstance(part, str):
                        parts.append(part)
                    elif isinstance(part, dict) and part.get("type") == "text":
                        parts.append(str(part.get("text", "")))
                    else:
                        text = getattr(part, "text", None)
                        if text:
                            parts.append(str(text))
                return "".join(parts)
            return str(content or "")
        except Exception:
            return ""

    @staticmethod
    def _normalize_summary(text: str) -> str:
        cleaned = (text or "").strip()
        # Remove common preambles.
        for prefix in ("AI Perspective:", "Explanation:", "Summary:"):
            if cleaned.lower().startswith(prefix.lower()):
                cleaned = cleaned[len(prefix):].strip()
        # Collapse excessive blank lines
        lines = [line.rstrip() for line in cleaned.splitlines()]
        normalized: list[str] = []
        blank = False
        for line in lines:
            if not line.strip():
                if not blank:
                    normalized.append("")
                blank = True
            else:
                normalized.append(line.strip())
                blank = False
        return "\n".join(normalized).strip()

    @staticmethod
    def _is_retryable(exc: Exception) -> bool:
        name = exc.__class__.__name__.lower()
        msg = str(exc).lower()
        retry_signals = [
            "timeout",
            "timed out",
            "rate limit",
            "429",
            "500",
            "502",
            "503",
            "504",
            "connection",
            "temporarily",
            "overloaded",
        ]
        if "ratelimit" in name or "timeout" in name or "connection" in name:
            return True
        return any(signal in msg for signal in retry_signals)

    @staticmethod
    def _friendly_error(exc: Exception) -> str:
        msg = str(exc).lower()
        name = exc.__class__.__name__.lower()
        if "authentication" in msg or "invalid api key" in msg or "401" in msg:
            return "AI explanation could not be generated because the Groq API key is invalid."
        if "rate limit" in msg or "429" in msg or "ratelimit" in name:
            return "AI explanation is temporarily unavailable due to rate limits. Please try again shortly."
        if "timeout" in msg or "timed out" in msg or "timeout" in name:
            return "AI explanation took too long to respond. Please try again."
        if "connection" in msg or "connection" in name:
            return "AI explanation is temporarily unavailable due to a connection issue."
        if "model" in msg and ("not found" in msg or "does not exist" in msg):
            return "The configured Groq model is unavailable. Please check GROQ_MODEL."
        return "AI explanation could not be generated right now. The original idea was saved."
