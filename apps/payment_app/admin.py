from django.contrib import admin

from .models import FinancialLedger, PaymentTransaction


@admin.register(FinancialLedger)
class FinancialLedgerAdmin(admin.ModelAdmin):
    pass


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    pass
