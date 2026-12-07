import json

from django.core.cache import cache
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from . import ai
from .models import Post

RATE_LIMIT = 20          # AI requests per user per window
RATE_WINDOW = 60 * 60    # seconds


def _error(message, status):
    return JsonResponse({"error": message}, status=status)


def _guard(request):
    """Return an error response, or None when the request may proceed."""
    if not request.user.is_authenticated:
        return _error("Please log in to use AI features.", 401)
    if not ai.is_enabled():
        return _error("AI features are not configured.", 503)
    key = f"ai-rate-{request.user.pk}"
    cache.add(key, 0, RATE_WINDOW)
    try:
        used = cache.incr(key)
    except ValueError:
        cache.set(key, 1, RATE_WINDOW)
        used = 1
    if used > RATE_LIMIT:
        return _error("AI usage limit reached. Try again later.", 429)
    return None


def _payload(request):
    try:
        data = json.loads(request.body or "{}")
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


def _visible_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.status != Post.Status.PUBLISHED and post.author != request.user:
        raise Http404
    return post


def _run(fn, *args):
    try:
        return JsonResponse({"result": fn(*args)})
    except ai.AIError as exc:
        return _error(str(exc), 502)


@require_POST
def excerpt(request):
    denied = _guard(request)
    if denied:
        return denied
    data = _payload(request)
    title = str(data.get("title", "")).strip()
    body = str(data.get("body", "")).strip()
    if len(body) < 50:
        return _error("Write a bit more of the post first (50+ characters).", 400)
    return _run(ai.make_excerpt, title, body)


@require_POST
def summary(request, slug):
    denied = _guard(request)
    if denied:
        return denied
    return _run(ai.summarize, _visible_post(request, slug))


@require_POST
def ask(request, slug):
    denied = _guard(request)
    if denied:
        return denied
    question = str(_payload(request).get("question", "")).strip()
    if not question:
        return _error("Type a question first.", 400)
    return _run(ai.answer, _visible_post(request, slug), question)
