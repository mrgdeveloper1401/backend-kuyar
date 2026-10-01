from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core_app.models import ModifyMixin, SoftDeleteMixin, ActiveMixin


class WalletAccountType(models.TextChoices):
    USER = "USER", _("کیف پول کاربر")
    BUILDING_FUND = "BUILDING_FUND", _("صندوق ساختمان")
    BUSINESS = "BUSINESS", _("کیف پول کسب‌وکار")
    PLATFORM = "PLATFORM", _("حساب پلتفرم")


class LedgerDirection(models.TextChoices):
    CREDIT = "CREDIT", _("واریز")
    DEBIT = "DEBIT", _("برداشت")


class PaymentGatewayChoices(models.TextChoices):
    GATEWAY = "GATEWAY", _("درگاه پرداخت")
    WALLET = "WALLET", _("کیف پول داخلی")


class PaymentStatusChoices(models.TextChoices):
    INITIATED = "INITIATED", _("شروع شده")
    SUCCESS = "SUCCESS", _("موفق")
    FAILED = "FAILED", _("ناموفق")
    CANCELED = "CANCELED", _("لغو شده")


class LedgerAccountTypeChoices(models.TextChoices):
    BUILDING_FUND = "BUILDING_FUND", _("صندوق ساختمان")
    USER_WALLET = "USER_WALLET", _("کیف پول کاربر")
    SYSTEM_COMMISSION = "SYSTEM_COMMISSION", _("کارمزد پلتفرم")


class PaymentPurposeChoices(models.TextChoices):
    BUILDING_CHARGE = "BUILDING_CHARGE", _("شارژ ساختمان")
    WALLET_CHARGE = "WALLET_CHARGE", _("شارژ کیف پول")
    PARKING_RESERVATION = "PARKING_RESERVATION", _("رزرو پارکینگ")
    MARKETPLACE_ESCROW = "MARKETPLACE_ESCROW", _("خرید کالا")


class ChargePeriodStatus(models.TextChoices):
    DRAFT = "DRAFT", _("پیش‌نویس")
    ISSUED = "ISSUED", _("صادر شده")
    CLOSED = "CLOSED", _("بسته شده")


class UnitChargeStatus(models.TextChoices):
    UNPAID = "UNPAID", _("پرداخت نشده")
    PARTIAL = "PARTIAL", _("پرداخت ناقص")
    PAID = "PAID", _("پرداخت شده")
    WAIVED = "WAIVED", _("بخشوده")


class BuildingExpenseCategory(models.TextChoices):
    JANITOR_SALARY = "JANITOR_SALARY", _("حقوق سرایدار")
    REPAIR = "REPAIR", _("تعمیرات مشترک")
    ELEVATOR = "ELEVATOR", _("آسانسور")
    CLEANING = "CLEANING", _("نظافت")
    UTILITY_WATER = "UTILITY_WATER", _("آب")
    UTILITY_ELECTRICITY = "UTILITY_ELECTRICITY", _("برق")
    UTILITY_GAS = "UTILITY_GAS", _("گاز")
    SECURITY = "SECURITY", _("نگهبانی / دوربین")
    INSURANCE = "INSURANCE", _("بیمه")
    GARDENING = "GARDENING", _("فضای سبز")
    LEGAL = "LEGAL", _("حقوقی / اداری")
    OTHER = "OTHER", _("سایر")


class BuildingExpenseStatus(models.TextChoices):
    PENDING = "PENDING", _("ثبت شده")
    PAID = "PAID", _("پرداخت شده")
    CANCELED = "CANCELED", _("لغو شده")


class SplitMethod(models.TextChoices):
    EQUAL = "EQUAL", _("مساوی بین واحدها")
    BY_AREA = "BY_AREA", _("بر اساس متراژ")
    CUSTOM = "CUSTOM", _("دستی")


class LedgerTransactionType(models.TextChoices):
    # کاربر
    WALLET_TOPUP = "WALLET_TOPUP", _("شارژ کیف پول")
    WALLET_PAYOUT = "WALLET_PAYOUT", _("برداشت از کیف پول")

    # ساختمان
    UNIT_CHARGE_PAYMENT = "UNIT_CHARGE_PAYMENT", _("پرداخت شارژ واحد")
    SHARED_BILL_PAYMENT = "SHARED_BILL_PAYMENT", _("پرداخت قبض مشترک")
    BUILDING_EXPENSE = "BUILDING_EXPENSE", _("هزینه از صندوق ساختمان")
    BUILDING_INCOME = "BUILDING_INCOME", _("درآمد متفرقه ساختمان")

    # پارکینگ / مارکت
    PARKING_RESERVATION = "PARKING_RESERVATION", _("رزرو پارکینگ")
    MARKETPLACE_ESCROW_HOLD = "MARKETPLACE_ESCROW_HOLD", _("بلوکه خرید کالا")
    MARKETPLACE_ESCROW_RELEASE = "MARKETPLACE_ESCROW_RELEASE", _("آزادسازی خرید کالا")
    MARKETPLACE_REFUND = "MARKETPLACE_REFUND", _("بازگشت وجه خرید")

    # خدمات محلی (آینده؛ ستون را الان بگذار)
    SERVICE_PAYMENT = "SERVICE_PAYMENT", _("پرداخت خدمات محلی")
    SERVICE_REFUND = "SERVICE_REFUND", _("بازگشت وجه خدمات")

    # کسب‌وکار
    BUSINESS_AD_BOOST = "BUSINESS_AD_BOOST", _("تبلیغ ویژه / نردبان")
    BUSINESS_VIP_ACTIVATION = (
        "BUSINESS_VIP_ACTIVATION",
        _("فعال‌سازی دیده شدن در محله همسایه"),
    )
    BUSINESS_SUBSCRIPTION = "BUSINESS_SUBSCRIPTION", _("اشتراک دوره‌ای کسب‌وکار")

    # سیستم
    PLATFORM_COMMISSION = "PLATFORM_COMMISSION", _("کارمزد پلتفرم")
    MANUAL_ADJUSTMENT = "MANUAL_ADJUSTMENT", _("اصلاح دستی")


class PaymentMethod(models.TextChoices):
    GATEWAY = "GATEWAY", _("درگاه پرداخت")
    WALLET = "WALLET", _("کیف پول داخلی")
    CASH = "CASH", _("نقدی")
    BANK_TRANSFER = "BANK_TRANSFER", _("کارت به کارت / واریز بانکی")


class PaymentTransaction(ModifyMixin, SoftDeleteMixin):
    """فقط تعامل با درگاه / ثبت رسید کارت‌به‌کارت.ارت. موفقیت یعنی بعداً لجر زده می‌شود."""

    payer_user = models.BigIntegerField(db_index=True)
    account = models.ForeignKey(
        # TODO, when clean migration remove this field
        "WalletAccount",
        on_delete=models.DO_NOTHING,
        related_name="payments",
        null=True,
    )
    amount = models.FloatField(default=0, db_default=0)
    method = models.CharField(
        max_length=20, choices=PaymentMethod.choices, null=True
    )  # TODO, when clean migration remove this field
    transaction_type = models.CharField(
        max_length=40,
        choices=LedgerTransactionType.choices,
        null=True,  # TODO, when clean migration remove this field
    )
    direction = models.CharField(
        max_length=100, choices=LedgerDirection.choices, null=True
    )

    reference_type = models.CharField(max_length=50, blank=True, default="")
    reference_id = models.CharField(max_length=64, blank=True, default="")

    tracking_code = models.CharField(max_length=100, blank=True, null=True)
    idempotency_key = models.CharField(
        max_length=64, unique=True, null=True
    )  # TODO, when clean migration remove this field
    status = models.CharField(
        max_length=20,
        choices=PaymentStatusChoices.choices,
        default=PaymentStatusChoices.INITIATED,
    )
    gateway_response = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "payment_transaction"


class WalletAccount(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    """یک ردیف موجودی واقعی. کاربر / صندوق ساختمان / کسب‌وکار / پلتفرم."""

    account_type = models.CharField(
        max_length=20, choices=WalletAccountType.choices, db_index=True
    )
    user_id = models.BigIntegerField(null=True, blank=True, db_index=True)
    building_id = models.BigIntegerField(null=True, blank=True, db_index=True)
    business_id = models.BigIntegerField(null=True, blank=True, db_index=True)

    balance = models.FloatField(default=0, db_default=0)

    class Meta:
        db_table = "wallet_account"


class LedgerEntry(ModifyMixin):
    """
    دفترکل تغییرناپذیر.
    SoftDelete ندارد. ویرایش موجودی فقط با ردیف جدید.
    هر انتقال داخلی = دو ردیف با group_id یکسان.
    """

    group_id = models.UUIDField(db_index=True)
    account = models.ForeignKey(
        WalletAccount, on_delete=models.DO_NOTHING, related_name="ledger_entries"
    )
    direction = models.CharField(max_length=10, choices=LedgerDirection.choices)
    amount = models.DecimalField(max_digits=14, decimal_places=0)
    balance_after = models.DecimalField(max_digits=14, decimal_places=0)

    transaction_type = models.CharField(
        max_length=40, choices=LedgerTransactionType.choices, db_index=True
    )
    payment_method = models.CharField(
        max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.WALLET
    )

    # مرجع به مدل اصلی (بدون FK بین‌اپ)
    reference_type = models.CharField(max_length=50, db_index=True)
    reference_id = models.CharField(max_length=64, db_index=True)

    account = models.ForeignKey(
        WalletAccount,
        on_delete=models.DO_NOTHING,
        null=True,
        blank=True,
        related_name="counterparty_entries",
    )
    payment_transaction_id = models.BigIntegerField(
        null=True, blank=True, db_index=True
    )

    actor_user_id = models.BigIntegerField(db_index=True)
    description = models.CharField(max_length=255, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "ledger_entry"
