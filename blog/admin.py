from django.contrib import admin

from .models import Category, Comment, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "status", "published_at")
    list_filter = ("status", "category", "created_at")
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}
    raw_id_fields = ("author",)
    date_hierarchy = "published_at"
    actions = ["make_published"]

    @admin.action(description="Publish selected posts")
    def make_published(self, request, queryset):
        for post in queryset:
            post.status = Post.Status.PUBLISHED
            post.save()


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "post", "created_at", "active")
    list_filter = ("active", "created_at")
    search_fields = ("body", "author__username")
    actions = ["approve", "hide"]

    @admin.action(description="Mark selected comments active")
    def approve(self, request, queryset):
        queryset.update(active=True)

    @admin.action(description="Hide selected comments")
    def hide(self, request, queryset):
        queryset.update(active=False)
