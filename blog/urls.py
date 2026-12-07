from django.urls import path

from . import ai_views, views

app_name = "blog"

urlpatterns = [
    path("", views.home, name="home"),
    path("category/<slug:category_slug>/", views.home, name="category"),
    path("my-posts/", views.my_posts, name="my_posts"),
    path("post/new/", views.post_create, name="post_create"),
    path("markdown/preview/", views.markdown_preview, name="markdown_preview"),
    path("ai/excerpt/", ai_views.excerpt, name="ai_excerpt"),
    path("post/<slug:slug>/ai/summary/", ai_views.summary, name="ai_summary"),
    path("post/<slug:slug>/ai/ask/", ai_views.ask, name="ai_ask"),
    path("post/<slug:slug>/", views.post_detail, name="post_detail"),
    path("post/<slug:slug>/edit/", views.post_edit, name="post_edit"),
    path("post/<slug:slug>/delete/", views.post_delete, name="post_delete"),
]
