from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import PaymentTransaction, WalletAccount


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    raw_id_fields = ("account",)
    list_per_page = 20
    show_full_result_count = False
    list_display = (
        "id",
        "account_id",
        "amount",
        "method",
        "status",
        "created_at",
        "updated_at",
    )
    list_display_links = list_display


@admin.register(WalletAccount)
class WalletAccountAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user_id",
        "account_type",
        "balance",
        "created_at",
        "updated_at",
        "is_active",
    )
    list_display_links = list_display
    list_per_page = 20
    search_fields = ("=user_id",)
    search_help_text = _("برای جست و جو میتوانید از ایدی کاربر استفاده کنید")
    list_filter = ("is_active", "created_at", "updated_at")
    show_full_result_count = False
