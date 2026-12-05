from django.contrib import admin
from django.db.models import Count
from django.utils.translation import gettext_lazy as _

from .models import (
    Message,
    ConversationParticipant,
    Conversation,
    MessageFiles,
    UploadFile,
)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    show_full_result_count = False
    raw_id_fields = ("conversation",)
    list_display = ("id", "conversation_id", "created_at", "get_file_count")
    list_display_links = list_display
    list_per_page = 20

    def get_queryset(self, request):
        qs = (
            super()
            .get_queryset(request)
            .annotate(
                file_count=Count("message_files"),
            )
        )
        return qs

    def get_file_count(self, obj):
        return obj.file_count

    get_file_count.short_description = _("تعداد فایل ها درون یک مسیج خاص")


@admin.register(ConversationParticipant)
class ConversationParticipantAdmin(admin.ModelAdmin):
    show_full_result_count = False
    raw_id_fields = ("conversation",)
    list_display = ("id", "conversation_id", "user_id", "created_at")
    list_display_links = list_display
    list_per_page = 20
    list_filter = ("created_at",)
    search_fields = ("=user_id", "=conversation_id")
    search_help_text = _(
        "برای جست و جو میتوانید از ای دی یوزر یا ایدی مکالمه استفاده کنید"
    )


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_display = ("id", "title", "building_id", "created_at")
    list_display_links = list_display
    list_per_page = 20
    list_filter = ("created_at",)
    search_fields = ("=user_id",)
    search_help_text = _("برای جست و جو میتوانید از ایدی یوزر استفاده کنید")


@admin.register(MessageFiles)
class MessageFilesAdmin(admin.ModelAdmin):
    show_full_result_count = False
    raw_id_fields = ("message", "message_file")
    list_display = ("id", "message_id", "created_at")
    list_display_links = list_display
    list_per_page = 20
    search_fields = ("=message_id",)
    search_help_text = _("برای جست و جو میتوانید از ایدی مسیج استفاده کنید")


# @admin.register(UserBlock)
# class UserBlockAdmin(admin.ModelAdmin):
#     list_display = ("id", "blocker_user_id", "blocked_user_id", "created_at")
#     list_display_links = list_display
#     list_per_page = 30


@admin.register(UploadFile)
class UploadFileAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_display = ("id", "media_type", "media_size", "upload_by_id")
    list_display_links = list_display
    list_per_page = 20
