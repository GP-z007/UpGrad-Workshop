from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Comment, Post


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user("alice", password="pass12345!")
        cls.bob = User.objects.create_user("bob", password="pass12345!")
        cls.cat = Category.objects.create(name="Tech")
        cls.pub = Post.objects.create(
            title="Hello World", body="First post", author=cls.alice,
            category=cls.cat, status=Post.Status.PUBLISHED,
        )
        cls.draft = Post.objects.create(title="Secret", body="Hidden", author=cls.alice)

    def test_slug_and_published_at(self):
        self.assertEqual(self.pub.slug, "hello-world")
        self.assertIsNotNone(self.pub.published_at)

    def test_unique_slug(self):
        p = Post.objects.create(title="Hello World", body="x", author=self.alice)
        self.assertEqual(p.slug, "hello-world-2")

    def test_home_lists_only_published(self):
        r = self.client.get(reverse("blog:home"))
        self.assertContains(r, "Hello World")
        self.assertNotContains(r, "Secret")

    def test_search(self):
        r = self.client.get(reverse("blog:home"), {"q": "nomatch"})
        self.assertNotContains(r, "Hello World")

    def test_category_filter(self):
        r = self.client.get(reverse("blog:category", args=["tech"]))
        self.assertContains(r, "Hello World")

    def test_draft_hidden_from_others(self):
        url = reverse("blog:post_detail", args=[self.draft.slug])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.login(username="alice", password="pass12345!")
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_create_requires_login(self):
        r = self.client.get(reverse("blog:post_create"))
        self.assertEqual(r.status_code, 302)

    def test_only_author_can_edit_or_delete(self):
        self.client.login(username="bob", password="pass12345!")
        self.assertEqual(
            self.client.get(reverse("blog:post_edit", args=[self.pub.slug])).status_code, 404
        )
        self.client.post(reverse("blog:post_delete", args=[self.pub.slug]))
        self.assertTrue(Post.objects.filter(pk=self.pub.pk).exists())

    def test_author_can_create_and_delete(self):
        self.client.login(username="alice", password="pass12345!")
        self.client.post(reverse("blog:post_create"), {
            "title": "New", "body": "Body", "status": "published", "category": self.cat.pk,
        })
        post = Post.objects.get(title="New")
        self.assertEqual(post.author, self.alice)
        self.client.post(reverse("blog:post_delete", args=[post.slug]))
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    def test_comment_requires_login(self):
        url = reverse("blog:post_detail", args=[self.pub.slug])
        self.client.post(url, {"body": "hi"})
        self.assertEqual(Comment.objects.count(), 0)
        self.client.login(username="bob", password="pass12345!")
        self.client.post(url, {"body": "hi"})
        self.assertEqual(Comment.objects.count(), 1)

    def test_register(self):
        r = self.client.post(reverse("accounts:register"), {
            "username": "carol", "email": "c@example.com",
            "password1": "S0me-strong-pass", "password2": "S0me-strong-pass",
        })
        self.assertEqual(r.status_code, 302)
        self.assertTrue(User.objects.filter(username="carol").exists())

    def test_pagination(self):
        for i in range(6):
            Post.objects.create(title=f"P{i}", body="b", author=self.alice,
                                status=Post.Status.PUBLISHED)
        r = self.client.get(reverse("blog:home"), {"page": 2})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.context["page_obj"]), 2)


class PostHelpersTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("dave", password="pass12345!")

    def test_summary_prefers_excerpt(self):
        p = Post.objects.create(title="A", body="word " * 100, excerpt="Short", author=self.user)
        self.assertEqual(p.summary, "Short")

    def test_summary_falls_back_to_body(self):
        p = Post.objects.create(title="B", body="word " * 100, author=self.user)
        self.assertTrue(p.summary.endswith("…"))

    def test_reading_time(self):
        p = Post.objects.create(title="C", body="word " * 450, author=self.user)
        self.assertEqual(p.reading_time, 2)
        p2 = Post.objects.create(title="D", body="tiny", author=self.user)
        self.assertEqual(p2.reading_time, 1)


from unittest.mock import patch

from django.core.cache import cache
from django.test import override_settings


@override_settings(GEMINI_API_KEY="test-key")
class AITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("erin", password="pass12345!")
        cls.post = Post.objects.create(
            title="AI post", body="word " * 60, author=cls.user,
            status=Post.Status.PUBLISHED,
        )

    def setUp(self):
        cache.clear()

    def test_requires_login(self):
        r = self.client.post(reverse("blog:ai_summary", args=[self.post.slug]))
        self.assertEqual(r.status_code, 401)

    @override_settings(GEMINI_API_KEY="")
    def test_disabled_without_key(self):
        self.client.login(username="erin", password="pass12345!")
        r = self.client.post(reverse("blog:ai_summary", args=[self.post.slug]))
        self.assertEqual(r.status_code, 503)

    def test_get_not_allowed(self):
        self.client.login(username="erin", password="pass12345!")
        r = self.client.get(reverse("blog:ai_summary", args=[self.post.slug]))
        self.assertEqual(r.status_code, 405)

    @patch("blog.ai.summarize", return_value="- point")
    def test_summary(self, mocked):
        self.client.login(username="erin", password="pass12345!")
        r = self.client.post(reverse("blog:ai_summary", args=[self.post.slug]))
        self.assertEqual(r.json(), {"result": "- point"})

    @patch("blog.ai.answer", return_value="42")
    def test_ask(self, mocked):
        self.client.login(username="erin", password="pass12345!")
        r = self.client.post(
            reverse("blog:ai_ask", args=[self.post.slug]),
            {"question": "why?"}, content_type="application/json",
        )
        self.assertEqual(r.json(), {"result": "42"})
        r = self.client.post(
            reverse("blog:ai_ask", args=[self.post.slug]),
            {"question": " "}, content_type="application/json",
        )
        self.assertEqual(r.status_code, 400)

    @patch("blog.ai.make_excerpt", return_value="Short")
    def test_excerpt_validation(self, mocked):
        self.client.login(username="erin", password="pass12345!")
        url = reverse("blog:ai_excerpt")
        r = self.client.post(url, {"title": "t", "body": "short"}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post(url, {"title": "t", "body": "x" * 80}, content_type="application/json")
        self.assertEqual(r.json(), {"result": "Short"})

    @patch("blog.ai.summarize", side_effect=__import__("blog.ai", fromlist=["AIError"]).AIError("down"))
    def test_ai_failure_is_graceful(self, mocked):
        self.client.login(username="erin", password="pass12345!")
        r = self.client.post(reverse("blog:ai_summary", args=[self.post.slug]))
        self.assertEqual(r.status_code, 502)

    @patch("blog.ai.summarize", return_value="x")
    def test_draft_hidden_from_other_users(self, mocked):
        draft = Post.objects.create(title="Draft", body="b", author=self.user)
        User.objects.create_user("frank", password="pass12345!")
        self.client.login(username="frank", password="pass12345!")
        r = self.client.post(reverse("blog:ai_summary", args=[draft.slug]))
        self.assertEqual(r.status_code, 404)


from .markup import render_markdown


class MarkdownTests(TestCase):
    def test_basic_formatting(self):
        html = render_markdown("# Title\n\n**bold** and `code`\n\n- a\n- b")
        self.assertIn("<h1>Title</h1>", html)
        self.assertIn("<strong>bold</strong>", html)
        self.assertIn("<code>code</code>", html)
        self.assertIn("<li>a</li>", html)

    def test_table_and_fenced_code(self):
        html = render_markdown("|a|b|\n|-|-|\n|1|2|\n\n```python\nprint('x')\n```")
        self.assertIn("<table>", html)
        self.assertIn("codehilite", html)

    def test_scripts_are_stripped(self):
        html = render_markdown("<script>alert(1)</script>[x](javascript:alert(1))")
        self.assertNotIn("<script", html)
        self.assertNotIn("javascript:", html)

    def test_links_get_rel(self):
        html = render_markdown("[site](https://example.org)")
        self.assertIn("noopener", html)

    def test_summary_strips_markdown(self):
        user = User.objects.create_user("gina", password="pass12345!")
        p = Post.objects.create(title="MD", body="# Heading\n\nSome **bold** text.\n\n```\ncode\n```", author=user)
        self.assertEqual(p.summary, "Heading Some bold text.")

    def test_detail_renders_markdown(self):
        user = User.objects.create_user("hank", password="pass12345!")
        p = Post.objects.create(title="R", body="## Sub", author=user, status=Post.Status.PUBLISHED)
        r = self.client.get(p.get_absolute_url())
        self.assertContains(r, "<h2>Sub</h2>", html=False)

    def test_preview_requires_login(self):
        r = self.client.post(reverse("blog:markdown_preview"), {"text": "x"}, content_type="application/json")
        self.assertEqual(r.status_code, 302)
