"""Markdown -> safe HTML.

Uses Python-Markdown for rendering and nh3 to sanitise the result, so authors
can write rich posts without being able to inject scripts. If the packages are
not installed, falls back to escaped plain text with line breaks.
"""
from django.utils.html import linebreaks

try:
    import markdown as _markdown
    import nh3
except ImportError:  # pragma: no cover
    _markdown = None
    nh3 = None

EXTENSIONS = ["fenced_code", "tables", "sane_lists", "codehilite"]
EXTENSION_CONFIGS = {
    "codehilite": {"guess_lang": False, "css_class": "codehilite"},
}

ALLOWED_TAGS = {
    "p", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6",
    "blockquote", "ul", "ol", "li", "strong", "em", "b", "i", "del", "s",
    "code", "pre", "span", "div", "a", "img", "sup", "sub",
    "table", "thead", "tbody", "tr", "th", "td",
}
ALLOWED_ATTRIBUTES = {
    "*": {"class"},
    "a": {"href", "title"},
    "img": {"src", "alt", "title"},
}


def render_markdown(text):
    """Return sanitised HTML for Markdown `text` (a plain str, safe to mark_safe)."""
    text = text or ""
    if _markdown is None or nh3 is None:
        return linebreaks(text, autoescape=True)
    html = _markdown.markdown(
        text,
        extensions=EXTENSIONS,
        extension_configs=EXTENSION_CONFIGS,
        output_format="html",
    )
    return nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        link_rel="noopener noreferrer nofollow",
    )
