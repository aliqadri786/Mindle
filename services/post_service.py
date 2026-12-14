"""Application-level post operations for IdeaVerse."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from config import Settings
from services.groq_service import GroqService
from services.supabase_service import SupabaseService
from utils.validators import validate_idea, validate_name

logger = logging.getLogger(__name__)


@dataclass
class SubmitResult:
    ok: bool
    post: dict | None = None
    error: str = ""
    warning: str = ""
    ai_status: str = "pending"


class PostService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.supabase = SupabaseService(settings)
        self.groq = GroqService(settings)

    def submit_idea(self, *, name_raw: str, idea_html_raw: str) -> SubmitResult:
        # 1) Validate
        name_result = validate_name(name_raw)
        if not name_result.ok:
            return SubmitResult(False, error=name_result.error)

        idea_result = validate_idea(idea_html_raw, max_plain=self.settings.max_idea_length)
        if not idea_result.ok:
            return SubmitResult(False, error=idea_result.error)

        # 2) Save original idea first (never lose it)
        create_result = self.supabase.create_post(
            author_name=name_result.value,
            original_content=idea_result.html,
            original_plaintext=idea_result.plain_text,
            ai_summary=None,
            ai_status="pending",
        )
        if not create_result.ok or not create_result.data:
            return SubmitResult(False, error=create_result.error or "Could not save your idea.")

        post = dict(create_result.data)
        post.setdefault("likes_count", 0)
        post.setdefault("viewer_has_liked", False)

        # 3) Generate AI summary
        ai_result = self.groq.generate_idea_summary(idea_result.plain_text, name_result.value)

        # 4) Persist AI result separately
        update_result = self.supabase.update_post_ai(
            str(post["id"]),
            ai_summary=ai_result.summary if ai_result.ok else None,
            ai_status=ai_result.status,
        )
        if update_result.ok and update_result.data:
            post.update(update_result.data)
        else:
            # Keep local view consistent even if update failed; post is already saved.
            post["ai_summary"] = ai_result.summary if ai_result.ok else None
            post["ai_status"] = ai_result.status
            if not ai_result.ok:
                logger.warning("AI result could not be persisted for post %s: %s", post.get("id"), update_result.error)

        warning = ""
        if not ai_result.ok:
            detail = ai_result.error or "Your idea was published, but the AI explanation is unavailable right now."
            warning = f"{detail} Your original idea has been published safely."

        return SubmitResult(True, post=post, warning=warning, ai_status=post.get("ai_status", "pending"))

    def regenerate_ai(self, post_id: str) -> SubmitResult:
        post_result = self.supabase.get_post_by_id(post_id)
        if not post_result.ok or not post_result.data:
            return SubmitResult(False, error=post_result.error or "Idea not found.")

        post = dict(post_result.data)
        plain = (post.get("original_plaintext") or "").strip()
        if not plain:
            # Derive from HTML if needed
            from utils.sanitization import html_to_plain_text

            plain = html_to_plain_text(post.get("original_content", ""))

        ai_result = self.groq.generate_idea_summary(plain, post.get("author_name", ""))
        update_result = self.supabase.update_post_ai(
            post_id,
            ai_summary=ai_result.summary if ai_result.ok else None,
            ai_status=ai_result.status,
        )
        if not update_result.ok:
            return SubmitResult(False, error=update_result.error, ai_status=ai_result.status)

        updated = dict(post)
        if update_result.data:
            updated.update(update_result.data)
        else:
            updated["ai_summary"] = ai_result.summary if ai_result.ok else None
            updated["ai_status"] = ai_result.status

        warning = "" if ai_result.ok else (ai_result.error or "AI explanation could not be generated.")
        return SubmitResult(ai_result.ok, post=updated, warning=warning, ai_status=updated.get("ai_status", "failed"))

    def list_posts(self, *, sort: str, limit: int, offset: int) -> dict[str, Any]:
        result = self.supabase.fetch_posts(sort=sort, limit=limit, offset=offset)
        rows = result.data if result.ok and isinstance(result.data, list) else []
        return {
            "ok": result.ok,
            "posts": rows,
            "error": result.error,
            "has_more": len(rows) >= limit,
        }

    def get_stats(self) -> dict[str, Any]:
        result = self.supabase.get_stats()
        if result.ok and isinstance(result.data, dict):
            data = result.data
        else:
            data = {"total_ideas": 0, "total_likes": 0, "unique_contributors": 0}
        return {"ok": result.ok, "stats": data, "error": result.error}

    def toggle_like(self, post_id: str) -> dict[str, Any]:
        result = self.supabase.toggle_like(post_id)
        return {
            "ok": result.ok,
            "liked": bool((result.data or {}).get("liked")) if result.ok else False,
            "likes_count": int((result.data or {}).get("likes_count", 0) or 0) if result.ok else None,
            "error": result.error,
        }

    def toggle_share(self, post_id: str) -> dict[str, Any]:
        result = self.supabase.toggle_share(post_id)
        return {
            "ok": result.ok,
            "shared": bool((result.data or {}).get("shared")) if result.ok else False,
            "shares_count": int((result.data or {}).get("shares_count", 0) or 0) if result.ok else None,
            "error": result.error,
        }
