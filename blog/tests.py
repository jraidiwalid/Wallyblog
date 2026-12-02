from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Post


class BlogViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_user(username="wally")
        cls.older = Post.objects.create(title="Older note", author=cls.author, content="First story", published=True)
        cls.newer = Post.objects.create(title="Newer note", author=cls.author, content="Second story", published=True)
        cls.draft = Post.objects.create(title="Private draft", author=cls.author, content="Not public")

    def test_homepage_shows_published_posts_newest_first_and_hides_drafts(self):
        response = self.client.get(reverse("blog:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Newer note")
        self.assertNotContains(response, "Private draft")
        self.assertLess(response.content.index(b"Newer note"), response.content.index(b"Older note"))

    def test_homepage_empty_state(self):
        Post.objects.all().delete()
        response = self.client.get(reverse("blog:home"))
        self.assertContains(response, "No posts yet")

    def test_published_detail_page_contains_content_and_author(self):
        response = self.client.get(reverse("blog:post_detail", args=[self.newer.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Second story")
        self.assertContains(response, "wally")

    def test_draft_and_unknown_post_return_404(self):
        self.assertEqual(self.client.get(reverse("blog:post_detail", args=[self.draft.slug])).status_code, 404)
        self.assertEqual(self.client.get(reverse("blog:post_detail", args=["no-such-post"])).status_code, 404)

    def test_duplicate_titles_get_distinct_slugs_and_title_edit_keeps_slug(self):
        other = Post.objects.create(title="Newer note", author=self.author, content="Again")
        self.assertNotEqual(self.newer.slug, other.slug)
        original_slug = self.newer.slug
        self.newer.title = "A renamed story"
        self.newer.save()
        self.assertEqual(self.newer.slug, original_slug)

    def test_admin_can_manage_posts_and_public_user_cannot(self):
        admin_user = get_user_model().objects.create_superuser(username="admin", password="a-secure-test-password")
        response = self.client.get("/admin/blog/post/")
        self.assertEqual(response.status_code, 302)
        self.client.force_login(admin_user)
        self.assertEqual(self.client.get("/admin/blog/post/").status_code, 200)
