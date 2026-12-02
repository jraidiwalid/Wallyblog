from django.urls import path
from . import views

app_name = "blog"
urlpatterns = [
    path("", views.homepage, name="home"),
    path("posts/<slug:slug>/", views.post_detail, name="post_detail"),
]
