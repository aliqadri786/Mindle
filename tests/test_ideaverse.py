"""Unit and integration-style tests for IdeaVerse.

Run with: python -m unittest tests.test_ideaverse -v
Tests use injected fakes; they never hit real Supabase/Groq services.
"""

from __future__ import annotations

import os
import sys
import unittest
from dataclasses import dataclass
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Settings  # noqa: E402
from services.groq_service import SYSTEM_PROMPT, GroqResult, GroqService  # noqa: E402
from services.post_service import PostService  # noqa: E402
from services.supabase_service import ServiceResult  # noqa: E402
from utils.formatting import format_display_date, initials, safe_int  # noqa: E402
from utils.sanitization import html_to_plain_text, sanitize_rich_text  # noqa: E402
from utils.validators import validate_idea, validate_name  # noqa: E402

settings = Settings(
    supabase_url="https://example.supabase.co",
    supabase_key="anon-key",
    groq_api_key="groq-key",
    groq_model="openai/gpt-oss-20b",
)


class TestValidators(unittest.TestCase):
    def test_valid_name(self):
        result = validate_name("  Ali   Akbar  ")
        self.assertTrue(result.ok)
        self.assertEqual(result.value, "Ali Akbar")

    def test_empty_name(self):
        self.assertFalse(validate_name("   ").ok)
        self.assertFalse(validate_name(None).ok)

    def test_name_max_length(self):
        self.assertFalse(validate_name("a" * 61).ok)
        self.assertTrue(validate_name("a" * 60).ok)

    def test_name_malicious(self):
        self.assertFalse(validate_name("<script>alert(1)</script>").ok)

    def test_empty_idea(self):
        result = validate_idea("<p><br></p>")
        self.assertFalse(result.ok)

    def test_valid_idea(self):
        result = validate_idea("<p>Hello <strong>world</strong></p>")
        self.assertTrue(result.ok)
        self.assertEqual(result.plain_text, "Hello world")
        self.assertIn("<strong>", result.html)

    def test_idea_length(self):
        result = validate_idea(f"<p>{'a' * 10001}</p>")
        self.assertFalse(result.ok)


class TestSanitization(unittest.TestCase):
    def test_script_removed(self):
        cleaned = sanitize_rich_text("<p>Hello</p><script>alert('xss')</script>")
        self.assertNotIn("script", cleaned.lower())
        self.assertIn("Hello", cleaned)

    def test_onclick_removed(self):
        cleaned = sanitize_rich_text('<p onclick="alert(1)">Hi</p>')
        self.assertNotIn("onclick", cleaned.lower())

    def test_safe_link(self):
        cleaned = sanitize_rich_text('<a href="https://example.com">Link</a>')
        self.assertIn("https://example.com", cleaned)
        self.assertIn("noopener", cleaned)

    def test_javascript_link_removed(self):
        cleaned = sanitize_rich_text('<a href="javascript:alert(1)">Bad</a>')
        self.assertNotIn("javascript", cleaned.lower())

    def test_data_uri_removed(self):
        cleaned = sanitize_rich_text('<a href="data:text/html;base64,xxxx">Bad</a>')
        self.assertNotIn("data:", cleaned.lower())

    def test_formatting_preserved(self):
        html = "<h2>Title</h2><ul><li>One</li><li>Two</li></ul><p><em>Em</em> and <u>under</u></p>"
        cleaned = sanitize_rich_text(html)
        for tag in ("h2", "ul", "li", "em", "u"):
            self.assertIn(f"<{tag}", cleaned)

    def test_plain_text_extraction(self):
        plain = html_to_plain_text("<p>Line one</p><p>Line <strong>two</strong></p>")
        self.assertIn("Line one", plain)
        self.assertIn("Line two", plain)

    def test_empty_html(self):
        self.assertEqual(sanitize_rich_text(""), "")
        self.assertEqual(sanitize_rich_text("<p><br></p>"), "")


class TestFormatting(unittest.TestCase):
    def test_initials(self):
        self.assertEqual(initials("Ali Akbar"), "AA")
        self.assertEqual(initials("Cher"), "CH")
        self.assertEqual(initials(""), "?")

    def test_date(self):
        value = "2026-12-10T20:00:00+00:00"
        self.assertIn("December 10, 2026", format_display_date(value))

    def test_safe_int(self):
        self.assertEqual(safe_int("12"), 12)
        self.assertEqual(safe_int(None), 0)


class TestGroqService(unittest.TestCase):
    def _service(self):
        return GroqService(settings)

    def test_missing_config(self):
        svc = GroqService(Settings("", "", "", "openai/gpt-oss-20b"))
        result = svc.generate_idea_summary("An idea")
        self.assertFalse(result.ok)
        self.assertEqual(result.status, "skipped")

    def test_success(self):
        svc = self._service()
        fake_response = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="Line one.\nLine two."))]
        )
        fake_client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(create=lambda **kwargs: fake_response)
            )
        )
        with patch.object(svc, "_get_client", return_value=fake_client):
            result = svc.generate_idea_summary("An idea")
        self.assertTrue(result.ok)
        self.assertEqual(result.status, "completed")
        self.assertIn("Line one", result.summary)

    def test_failure(self):
        svc = self._service()

        def boom(**kwargs):
            raise RuntimeError("rate limit exceeded")

        fake_client = SimpleNamespace(
            chat=SimpleNamespace(completions=SimpleNamespace(create=boom))
        )
        with patch.object(svc, "_get_client", return_value=fake_client):
            result = svc.generate_idea_summary("An idea")
        self.assertFalse(result.ok)
        self.assertEqual(result.status, "failed")
        self.assertIn("rate limit", result.error.lower())

    def test_system_prompt(self):
        self.assertIn("4–5 concise", SYSTEM_PROMPT)
        self.assertIn("Never invent facts", SYSTEM_PROMPT)


class FakeSupabase:
    def __init__(self):
        self.posts = {}
        self.likes = {}
        self.next_id = 1

    def create_post(self, **kwargs):
        pid = f"post-{self.next_id}"
        self.next_id += 1
        post = dict(kwargs)
        post["id"] = pid
        post.setdefault("likes_count", 0)
        post.setdefault("created_at", "2026-12-10T20:00:00+00:00")
        self.posts[pid] = post
        return ServiceResult(True, post)

    def update_post_ai(self, post_id, *, ai_summary, ai_status):
        post = self.posts.get(post_id)
        if not post:
            return ServiceResult(False, None, "not found")
        post["ai_summary"] = ai_summary
        post["ai_status"] = ai_status
        return ServiceResult(True, dict(post))

    def get_post_by_id(self, post_id):
        post = self.posts.get(post_id)
        return ServiceResult(True, dict(post)) if post else ServiceResult(False, None, "not found")

    def fetch_posts(self, *, sort, limit, offset):
        rows = list(self.posts.values())
        if sort == "oldest":
            rows = sorted(rows, key=lambda p: p["created_at"])
        elif sort == "most_liked":
            rows = sorted(rows, key=lambda p: -p["likes_count"])
        else:
            rows = sorted(rows, key=lambda p: p["created_at"], reverse=True)
        return ServiceResult(True, rows[offset : offset + limit])

    def get_stats(self):
        return ServiceResult(
            True,
            {
                "total_ideas": len(self.posts),
                "total_likes": sum(p.get("likes_count", 0) for p in self.posts.values()),
                "unique_contributors": len({p["author_name"] for p in self.posts.values()}),
            },
        )

    def toggle_like(self, post_id):
        post = self.posts.get(post_id)
        if not post:
            return ServiceResult(False, None, "not found")
        liked = post_id not in self.likes
        if liked:
            self.likes[post_id] = True
        else:
            self.likes.pop(post_id, None)
        post["likes_count"] = 1 if liked else 0
        return ServiceResult(True, {"liked": liked, "likes_count": post["likes_count"]})


class TestPostService(unittest.TestCase):
    def setUp(self):
        self.fake = FakeSupabase()
        self.service = PostService(settings)
        self.service.supabase = self.fake
        self.service.groq = self._fake_groq()

    def _fake_groq(self):
        return SimpleNamespace(
            generate_idea_summary=lambda text, author="": GroqResult(
                True, "AI explanation here.", "completed"
            )
        )

    def test_valid_submission(self):
        result = self.service.submit_idea(name_raw="Ali", idea_html_raw="<p>My idea</p>")
        self.assertTrue(result.ok)
        self.assertEqual(result.post["ai_status"], "completed")
        self.assertEqual(result.post["ai_summary"], "AI explanation here.")
        self.assertIn("My idea", result.post["original_content"])

    def test_empty_name(self):
        result = self.service.submit_idea(name_raw="", idea_html_raw="<p>Idea</p>")
        self.assertFalse(result.ok)
        self.assertEqual(len(self.fake.posts), 0)

    def test_empty_idea(self):
        result = self.service.submit_idea(name_raw="Ali", idea_html_raw="<p><br></p>")
        self.assertFalse(result.ok)
        self.assertEqual(len(self.fake.posts), 0)

    def test_groq_failure_preserves_idea(self):
        self.service.groq = SimpleNamespace(
            generate_idea_summary=lambda text, author="": GroqResult(
                False, "", "failed", "AI unavailable"
            )
        )
        result = self.service.submit_idea(name_raw="Ali", idea_html_raw="<p>Original idea text</p>")
        self.assertTrue(result.ok)
        self.assertIn("original", result.warning.lower())
        self.assertEqual(result.post["ai_status"], "failed")
        self.assertIn("Original idea text", result.post["original_content"])
        self.assertIsNone(result.post["ai_summary"])

    def test_supabase_failure(self):
        self.fake.create_post = lambda **kwargs: ServiceResult(False, None, "db down")
        result = self.service.submit_idea(name_raw="Ali", idea_html_raw="<p>Idea</p>")
        self.assertFalse(result.ok)
        self.assertIn("db down", result.error)

    def test_like_unlike(self):
        result = self.service.submit_idea(name_raw="Ali", idea_html_raw="<p>Idea</p>")
        pid = result.post["id"]
        like1 = self.service.toggle_like(pid)
        self.assertTrue(like1["liked"])
        self.assertEqual(like1["likes_count"], 1)
        like2 = self.service.toggle_like(pid)
        self.assertFalse(like2["liked"])
        self.assertEqual(like2["likes_count"], 0)

    def test_sorting(self):
        for i in range(3):
            self.service.submit_idea(name_raw="Ali", idea_html_raw=f"<p>Idea {i}</p>")
        latest = self.service.list_posts(sort="latest", limit=2, offset=0)
        self.assertEqual(len(latest["posts"]), 2)
        self.assertTrue(latest["has_more"])
        page2 = self.service.list_posts(sort="latest", limit=2, offset=2)
        self.assertEqual(len(page2["posts"]), 1)
        self.assertFalse(page2["has_more"])

    def test_stats(self):
        self.service.submit_idea(name_raw="Ali", idea_html_raw="<p>Idea</p>")
        stats = self.service.get_stats()["stats"]
        self.assertEqual(stats["total_ideas"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
