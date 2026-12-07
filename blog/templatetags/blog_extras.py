from django import template
from django.utils.safestring import mark_safe

from blog.markup import render_markdown

register = template.Library()


@register.filter(name="render_md")
def render_md(value):
    return mark_safe(render_markdown(value))
