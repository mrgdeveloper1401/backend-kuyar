from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import UserWallet, PaymentTransaction


@admin.register(UserWallet)
class FinancialLedgerAdmin(admin.ModelAdmin):
    list_display = ("id", 'user_id', "amount", "created_at", "updated_at")
    list_display_links = list_display
    show_full_result_count = False
    list_per_page = 20
    list_filter = ("created_at", "updated_at")
    search_fields = ("user_id",)
    search_help_text = _("برای جست و جو میتوانید از ایدی کاربر استفاده کنید")


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    pass
