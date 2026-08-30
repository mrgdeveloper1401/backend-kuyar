from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core_app.models import ModifyMixin


class PaymentGatewayChoices(models.TextChoices):
    ZARINPAL = "ZARINPAL", _("زرین‌پال")
    WALLET = "WALLET", _("کیف پول داخلی")


class PaymentStatusChoices(models.TextChoices):
    INITIATED = "INITIATED", _("شروع شده")
    SUCCESS = "SUCCESS", _("موفق")
    FAILED = "FAILED", _("ناموفق")


class LedgerAccountTypeChoices(models.TextChoices):
    BUILDING_FUND = "BUILDING_FUND", _("صندوق ساختمان")
    USER_WALLET = "USER_WALLET", _("کیف پول کاربر")
    SYSTEM_COMMISSION = "SYSTEM_COMMISSION", _("کارمزد پلتفرم")


class PaymentPurposeChoices(models.TextChoices):
    BUILDING_CHARGE = "BUILDING_CHARGE", _("شارژ ساختمان")
    PARKING_RESERVATION = "PARKING_RESERVATION", _("رزرو پارکینگ")
    MARKETPLACE_ESCROW = "MARKETPLACE_ESCROW", _("خرید کالا")


class PaymentTransaction(ModifyMixin):
    user_id = models.BigIntegerField(db_index=True)
    amount = models.DecimalField(max_digits=14, decimal_places=0)

    gateway = models.CharField(
        max_length=20,
        choices=PaymentGatewayChoices.choices,
        default=PaymentGatewayChoices.ZARINPAL,
    )
    purpose = models.CharField(max_length=30, choices=PaymentPurposeChoices.choices)

    # کلید مرجع در ماژول مربوطه (مثلاً reservation_id یا building_charge_id)
    reference_id = models.CharField(max_length=100, db_index=True)

    authority = models.CharField(max_length=100, blank=True, null=True, unique=True)
    tracking_code = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=PaymentStatusChoices.choices,
        default=PaymentStatusChoices.INITIATED,
    )

    gateway_response = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "payment_transaction"


class FinancialLedger(ModifyMixin):
    transaction = models.ForeignKey(
        PaymentTransaction, on_delete=models.DO_NOTHING, related_name="ledger_entries"
    )
    account_type = models.CharField(
        max_length=30, choices=LedgerAccountTypeChoices.choices
    )
    account_reference_id = models.BigIntegerField(
        help_text=_("مثلا building_id یا user_id")
    )

    debit = models.DecimalField(
        max_digits=14, decimal_places=0, default=0, help_text=_("بدهکار")
    )
    credit = models.DecimalField(
        max_digits=14, decimal_places=0, default=0, help_text=_("بستانکار")
    )
    description = models.CharField(max_length=255)

    class Meta:
        db_table = "payment_ledger"
