from django.shortcuts import get_object_or_404, render
from .models import Post


def homepage(request):
    posts = Post.objects.filter(published=True).select_related("author")
    return render(request, "blog/home.html", {"posts": posts})


def post_detail(request, slug):
    post = get_object_or_404(Post.objects.select_related("author"), slug=slug, published=True)
    return render(request, "blog/post_detail.html", {"post": post})
