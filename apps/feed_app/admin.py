from django.contrib import admin

from .models import Comment, Post, PostReaction, PostReport


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "author_user_id",
        "parent_id",
        "created_at",
        "updated_at",
        "is_active",
    )
    list_per_page = 30
    list_filter = ("created_at", "updated_at", "is_active")
    list_editable = ("is_active",)
    show_full_result_count = False
    list_display_links = ("id", "author_user_id", "parent_id")
    raw_id_fields = ("parent", "post")


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_display = (
        "id",
        "author_user_id",
        "scope",
        "building_id",
        "neighborhood_id",
        "image_count",
        "created_at",
        "updated_at",
        "is_active",
    )
    list_per_page = 30
    list_filter = ("created_at", "updated_at", "is_active")
    list_editable = ("is_active",)
    list_display_links = ("id", "author_user_id", "scope")

    def image_count(self, obj):
        return len(obj.images) if obj.images else 0

    image_count.short_description = "تعداد عکس های هر پست"


@admin.register(PostReaction)
class PostReactionAdmin(admin.ModelAdmin):
    raw_id_fields = ("post",)


@admin.register(PostReport)
class PostReportAdmin(admin.ModelAdmin):
    list_per_page = 30
    list_display = (
        "id",
        "post_id",
        "user_id",
        "created_at",
        "updated_at",
        "title",
        "is_active",
    )
    list_display_links = list_display
    raw_id_fields = ("post",)
