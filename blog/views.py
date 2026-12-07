from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
import json

from django.http import Http404, JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CommentForm, PostForm
from .markup import render_markdown
from .models import Category, Post

POSTS_PER_PAGE = 5


def home(request, category_slug=None):
    posts = Post.published.select_related("author", "category")
    category = None
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        posts = posts.filter(category=category)

    query = request.GET.get("q", "").strip()
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(body__icontains=query))

    page = Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get("page"))
    return render(
        request,
        "blog/home.html",
        {
            "page_obj": page,
            "query": query,
            "category": category,
            "categories": Category.objects.all(),
        },
    )


def post_detail(request, slug):
    post = get_object_or_404(Post.objects.select_related("author", "category"), slug=slug)
    if post.status != Post.Status.PUBLISHED and post.author != request.user:
        raise Http404

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"/accounts/login/?next={post.get_absolute_url()}")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, "Comment added.")
            return redirect(post)
    else:
        form = CommentForm()

    comments = post.comments.filter(active=True).select_related("author")
    return render(
        request,
        "blog/post_detail.html",
        {"post": post, "comments": comments, "form": form},
    )


@login_required
def my_posts(request):
    posts = Post.objects.filter(author=request.user).select_related("category")
    return render(request, "blog/my_posts.html", {"posts": posts})


@login_required
def post_create(request):
    form = PostForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Post created.")
        return redirect(post)
    return render(request, "blog/post_form.html", {"form": form, "heading": "New post"})


@login_required
def post_edit(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)
    form = PostForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Post updated.")
        return redirect(post)
    return render(request, "blog/post_form.html", {"form": form, "heading": "Edit post"})


@login_required
def post_delete(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect("blog:my_posts")
    return render(request, "blog/post_confirm_delete.html", {"post": post})


@login_required
@require_POST
def markdown_preview(request):
    try:
        text = str(json.loads(request.body or "{}").get("text", ""))
    except ValueError:
        text = ""
    return JsonResponse({"html": render_markdown(text[:50000])})
