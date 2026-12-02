from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="blog_posts")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:200] or "post"
            candidate = base_slug
            suffix = 2
            posts = type(self).objects.all()
            if self.pk:
                posts = posts.exclude(pk=self.pk)
            while posts.filter(slug=candidate).exists():
                candidate = f"{base_slug[:210 - len(str(suffix))]}-{suffix}"
                suffix += 1
            self.slug = candidate

        was_published = False
        if self.pk:
            was_published = type(self).objects.filter(pk=self.pk, published=True).exists()
        if self.published and (not self.pk or not was_published):
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
