"""Supabase data access for IdeaVerse."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from config import Settings

logger = logging.getLogger(__name__)


@dataclass
class ServiceResult:
    ok: bool
    data: Any = None
    error: str = ""


class SupabaseService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = None
        self._anon_auth_ready = False

    @property
    def configured(self) -> bool:
        return bool(self.settings.supabase_url and self.settings.supabase_key)

    def get_client(self):
        if self._client is not None:
            return self._client
        if not self.configured:
            raise RuntimeError("Supabase is not configured.")
        from supabase import Client, create_client  # lazy import

        self._client = create_client(self.settings.supabase_url, self.settings.supabase_key)
        return self._client

    # ------------------------------------------------------------------
    # Auth
    # ------------------------------------------------------------------
    def ensure_anonymous_user(self) -> ServiceResult:
        """Ensure an anonymous authenticated session exists. Returns user_id."""
        if not self.configured:
            return ServiceResult(False, None, "Supabase is not configured.")
        try:
            client = self.get_client()
            session = None
            user = None
            try:
                session_resp = client.auth.get_session()
                session = getattr(session_resp, "session", None)
                user = getattr(session, "user", None) if session else None
            except Exception:
                session = None
                user = None

            if user and getattr(user, "id", None):
                self._anon_auth_ready = True
                return ServiceResult(True, {"user_id": str(user.id), "is_anonymous": True})

            # Create a new anonymous session (Supabase Anonymous Auth must be enabled).
            auth_resp = client.auth.sign_in_anonymously()
            user = getattr(auth_resp, "user", None)
            session = getattr(auth_resp, "session", None)
            if not user and session is not None:
                user = getattr(session, "user", None)
            if not user or not getattr(user, "id", None):
                return ServiceResult(
                    False,
                    None,
                    "Anonymous authentication failed. Enable Anonymous Auth in Supabase.",
                )
            self._anon_auth_ready = True
            return ServiceResult(True, {"user_id": str(user.id), "is_anonymous": True})
        except Exception as exc:  # noqa: BLE001
            logger.exception("Anonymous auth failed")
            return ServiceResult(False, None, self._friendly_error(exc, "sign in anonymously"))

    def get_user_id(self) -> str | None:
        try:
            client = self.get_client()
            resp = client.auth.get_session()
            session = getattr(resp, "session", None)
            user = getattr(session, "user", None) if session else None
            if user and getattr(user, "id", None):
                return str(user.id)
        except Exception:
            return None
        return None

    # ------------------------------------------------------------------
    # Posts
    # ------------------------------------------------------------------
    def create_post(
        self,
        *,
        author_name: str,
        original_content: str,
        original_plaintext: str,
        ai_summary: str | None,
        ai_status: str,
    ) -> ServiceResult:
        if not self.configured:
            return ServiceResult(False, None, "Supabase is not configured.")
        payload = {
            "author_name": author_name,
            "original_content": original_content,
            "original_plaintext": original_plaintext,
            "ai_summary": ai_summary,
            "ai_status": ai_status,
            "likes_count": 0,
            "is_published": True,
        }
        try:
            client = self.get_client()
            resp = client.table("posts").insert(payload).execute()
            data = self._first(resp)
            if not data:
                return ServiceResult(False, None, "The idea could not be saved. Please try again.")
            return ServiceResult(True, data)
        except Exception as exc:  # noqa: BLE001
            logger.exception("create_post failed")
            return ServiceResult(False, None, self._friendly_error(exc, "save your idea"))

    def update_post_ai(self, post_id: str, *, ai_summary: str | None, ai_status: str) -> ServiceResult:
        if not self.configured:
            return ServiceResult(False, None, "Supabase is not configured.")
        try:
            client = self.get_client()
            # SECURITY DEFINER RPC: the publishable key may update AI fields only.
            resp = client.rpc(
                "set_post_ai_summary",
                {
                    "p_post_id": post_id,
                    "p_summary": ai_summary or "",
                    "p_status": ai_status,
                },
            ).execute()
            post_result = self.get_post_by_id(post_id)
            data = post_result.data if post_result.ok else None
            return ServiceResult(True, data)
        except Exception as exc:  # noqa: BLE001
            logger.exception("update_post_ai failed")
            return ServiceResult(False, None, self._friendly_error(exc, "update the AI explanation"))

    def get_post_by_id(self, post_id: str) -> ServiceResult:
        if not self.configured:
            return ServiceResult(False, None, "Supabase is not configured.")
        try:
            client = self.get_client()
            resp = (
                client.table("posts")
                .select("id,author_name,original_content,original_plaintext,ai_summary,ai_status,likes_count,shares_count,created_at")
                .eq("id", post_id)
                .eq("is_published", True)
                .limit(1)
                .execute()
            )
            data = self._first(resp)
            if not data:
                return ServiceResult(False, None, "Post not found.")
            return ServiceResult(True, data)
        except Exception as exc:  # noqa: BLE001
            logger.exception("get_post_by_id failed")
            return ServiceResult(False, None, self._friendly_error(exc, "load this idea"))

    def fetch_posts(self, *, sort: str = "latest", limit: int = 10, offset: int = 0) -> ServiceResult:
        """Fetch posts with viewer_has_liked using RPC (preferred) with fallback."""
        if not self.configured:
            return ServiceResult(False, [], "Supabase is not configured.")

        # Preferred: RPC that returns viewer_has_liked in one query.
        try:
            client = self.get_client()
            rpc_resp = client.rpc(
                "get_posts_feed",
                {"p_sort": sort, "p_limit": limit, "p_offset": offset},
            ).execute()
            rows = self._rows(rpc_resp)
            return ServiceResult(True, rows)
        except Exception as rpc_exc:  # noqa: BLE001
            logger.warning("get_posts_feed RPC failed, falling back to table query: %s", rpc_exc)

        # Fallback: direct table query + separate liked lookup.
        try:
            client = self.get_client()
            query = (
                client.table("posts")
                .select("id,author_name,original_content,ai_summary,ai_status,likes_count,shares_count,created_at")
                .eq("is_published", True)
            )
            if sort == "most_liked":
                query = query.order("likes_count", desc=True).order("created_at", desc=True)
            elif sort == "oldest":
                query = query.order("created_at", desc=False)
            else:
                query = query.order("created_at", desc=True)

            start = max(0, offset)
            end = start + max(1, limit) - 1
            resp = query.range(start, end).execute()
            rows = self._rows(resp)

            # Attach viewer_has_liked (best effort)
            user_id = self.get_user_id()
            liked_ids: set[str] = set()
            shared_ids: set[str] = set()
            if user_id and rows:
                post_ids = [r["id"] for r in rows if r.get("id")]
                try:
                    likes_resp = (
                        client.table("likes")
                        .select("post_id")
                        .eq("user_id", user_id)
                        .in_("post_id", post_ids)
                        .execute()
                    )
                    liked_ids = {str(r["post_id"]) for r in self._rows(likes_resp) if r.get("post_id")}
                except Exception:
                    liked_ids = set()
                try:
                    shares_resp = (
                        client.table("shares")
                        .select("post_id")
                        .eq("user_id", user_id)
                        .in_("post_id", post_ids)
                        .execute()
                    )
                    shared_ids = {str(r["post_id"]) for r in self._rows(shares_resp) if r.get("post_id")}
                except Exception:
                    shared_ids = set()

            for row in rows:
                row["viewer_has_liked"] = str(row.get("id")) in liked_ids
                row["viewer_has_shared"] = str(row.get("id")) in shared_ids
            return ServiceResult(True, rows)
        except Exception as exc:  # noqa: BLE001
            logger.exception("fetch_posts failed")
            return ServiceResult(False, [], self._friendly_error(exc, "load ideas"))

    def get_stats(self) -> ServiceResult:
        if not self.configured:
            return ServiceResult(False, None, "Supabase is not configured.")
        # Preferred RPC
        try:
            client = self.get_client()
            resp = client.rpc("get_community_stats").execute()
            row = self._first(resp)
            if row:
                return ServiceResult(
                    True,
                    {
                        "total_ideas": int(row.get("total_ideas", 0) or 0),
                        "total_likes": int(row.get("total_likes", 0) or 0),
                        "unique_contributors": int(row.get("unique_contributors", 0) or 0),
                    },
                )
        except Exception as exc:  # noqa: BLE001
            logger.warning("get_community_stats RPC failed, falling back: %s", exc)

        # Fallback: compute from posts table (may be approximate for unique contributors if large).
        try:
            client = self.get_client()
            resp = client.table("posts").select("author_name,likes_count").eq("is_published", True).execute()
            rows = self._rows(resp)
            total_ideas = len(rows)
            total_likes = sum(int(r.get("likes_count", 0) or 0) for r in rows)
            unique_contributors = len({str(r.get("author_name", "")).strip().lower() for r in rows if str(r.get("author_name", "")).strip()})
            return ServiceResult(
                True,
                {
                    "total_ideas": total_ideas,
                    "total_likes": total_likes,
                    "unique_contributors": unique_contributors,
                },
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("get_stats failed")
            return ServiceResult(False, None, self._friendly_error(exc, "load community stats"))

    # ------------------------------------------------------------------
    # Likes
    # ------------------------------------------------------------------
    def toggle_share(self, post_id: str) -> ServiceResult:
        """Toggle share for the current anonymous user. Uses atomic RPC."""
        if not self.configured:
            return ServiceResult(False, None, "Supabase is not configured.")

        auth = self.ensure_anonymous_user()
        if not auth.ok:
            return ServiceResult(False, None, auth.error)

        try:
            client = self.get_client()
            resp = client.rpc("toggle_share", {"p_post_id": post_id}).execute()
            row = self._first(resp)
            if not row:
                rows = self._rows(resp)
                row = rows[0] if rows else None
            if not row:
                return ServiceResult(False, None, "Could not update share. Please try again.")
            return ServiceResult(
                True,
                {
                    "shared": bool(row.get("shared")),
                    "shares_count": int(row.get("shares_count", 0) or 0),
                },
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("toggle_share RPC failed")
            return ServiceResult(False, None, self._friendly_error(exc, "update this share"))

    def toggle_like(self, post_id: str) -> ServiceResult:
        """Toggle like for the current anonymous user. Uses atomic RPC."""
        if not self.configured:
            return ServiceResult(False, None, "Supabase is not configured.")

        auth = self.ensure_anonymous_user()
        if not auth.ok:
            return ServiceResult(False, None, auth.error)

        try:
            client = self.get_client()
            resp = client.rpc("toggle_like", {"p_post_id": post_id}).execute()
            row = self._first(resp)
            if not row:
                # Some PostgREST versions return list directly
                rows = self._rows(resp)
                row = rows[0] if rows else None
            if not row:
                return ServiceResult(False, None, "Could not update like. Please try again.")
            return ServiceResult(
                True,
                {
                    "liked": bool(row.get("liked")),
                    "likes_count": int(row.get("likes_count", 0) or 0),
                },
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("toggle_like RPC failed")
            # Fallback: manual toggle (still protected by RLS + unique constraint).
            return self._toggle_like_fallback(post_id)

    def _toggle_like_fallback(self, post_id: str) -> ServiceResult:
        try:
            client = self.get_client()
            user_id = self.get_user_id()
            if not user_id:
                return ServiceResult(False, None, "Anonymous session not available.")

            # Check existing like
            existing = (
                client.table("likes")
                .select("id")
                .eq("post_id", post_id)
                .eq("user_id", user_id)
                .limit(1)
                .execute()
            )
            existing_row = self._first(existing)
            if existing_row and existing_row.get("id"):
                client.table("likes").delete().eq("id", existing_row["id"]).execute()
                liked = False
            else:
                client.table("likes").insert({"post_id": post_id, "user_id": user_id}).execute()
                liked = True

            # Read authoritative count
            post_resp = (
                client.table("posts")
                .select("likes_count")
                .eq("id", post_id)
                .limit(1)
                .execute()
            )
            post_row = self._first(post_resp) or {}
            return ServiceResult(True, {"liked": liked, "likes_count": int(post_row.get("likes_count", 0) or 0)})
        except Exception as exc:  # noqa: BLE001
            msg = str(exc).lower()
            if "duplicate" in msg or "unique" in msg:
                # Already liked; treat as liked and fetch count.
                try:
                    client = self.get_client()
                    post_resp = client.table("posts").select("likes_count").eq("id", post_id).limit(1).execute()
                    post_row = self._first(post_resp) or {}
                    return ServiceResult(True, {"liked": True, "likes_count": int(post_row.get("likes_count", 0) or 0)})
                except Exception:
                    pass
            return ServiceResult(False, None, self._friendly_error(exc, "update this like"))

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _rows(response: Any) -> list[dict]:
        data = getattr(response, "data", None)
        if data is None:
            return []
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return [data]
        return []

    @classmethod
    def _first(cls, response: Any) -> dict | None:
        rows = cls._rows(response)
        return rows[0] if rows else None

    @staticmethod
    def _friendly_error(exc: Exception, action: str) -> str:
        msg = str(exc).lower()
        if "failed to fetch" in msg or "connection" in msg or "nodename nor servname" in msg:
            return f"Could not {action} because the database connection failed. Check your Supabase URL and network."
        if "jwt" in msg or "apikey" in msg or "invalid api key" in msg or "401" in msg:
            return f"Could not {action} because the Supabase key is invalid."
        if "row-level security" in msg or "rls" in msg or "permission denied" in msg or "42501" in msg:
            return f"Could not {action} because of a database permission policy. Check Supabase RLS policies."
        if "duplicate key" in msg or "unique constraint" in msg:
            return "This action was already completed."
        if "relation" in msg and "does not exist" in msg:
            return "Database tables were not found. Run the SQL scripts in the database/ folder."
        return f"Could not {action}. Please try again."
