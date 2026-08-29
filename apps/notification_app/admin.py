from django.contrib import admin

from apps.notification_app.models import UserNotification


@admin.register(UserNotification)
class UserNotificationAdmin(admin.ModelAdmin):
    show_full_result_count = False
    # raw_id_fields = ("user",)
    list_display = ("id", "user_id", "is_read", "is_active", "created_at", "updated_at")
    list_display_links = (
        "id",
        "user_id",
        "is_read",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_per_page = 30
    list_filter = ("is_read", "is_active", "created_at")
