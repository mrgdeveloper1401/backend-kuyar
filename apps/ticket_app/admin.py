from django.contrib import admin

from apps.ticket_app.models import SupportTicket, SupportTicketMessage


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    list_display = (
        "id",
        "requester_user_id",
        "category",
        "status",
        "subject",
        "created_at",
        "is_active",
    )
    list_editable = ("is_active",)
    list_display_links = (
        "id",
        "requester_user_id",
        "category",
        "status",
        "subject",
        "created_at",
    )
    list_filter = ("category", "status")
    search_fields = ("=requester_user_id", "subject")


@admin.register(SupportTicketMessage)
class SupportTicketMessageAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("ticket",)
    list_display = ("id", "ticket_id", "author_user_id", "created_at")
    list_display_links = list_display
    list_filter = ("is_active",)
