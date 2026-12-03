from django.contrib.postgres.fields import DateTimeRangeField
from django.db import models

from django.utils.translation import gettext_lazy as _

from apps.core_app.models import ModifyMixin, ActiveMixin, SoftDeleteMixin


class ParkingSpotKind(models.TextChoices):
    UNIT = "UNIT", _("پارکینگ واحد")
    GUEST = "GUEST", _("پارکینگ مهمان")


class UnitChargeStatus(models.TextChoices):
    UNPAID = "UNPAID", _("پرداخت نشده")
    PARTIAL = "PARTIAL", _("پرداخت ناقص")
    PAID = "PAID", _("پرداخت شده")
    WAIVED = "WAIVED", _("بخشوده")


class SupportTicketStatus(models.TextChoices):
    OPEN = "OPEN", _("باز")
    IN_PROGRESS = "IN_PROGRESS", _("در حال بررسی")
    WAITING_USER = "WAITING_USER", _("منتظر کاربر")
    RESOLVED = "RESOLVED", _("حل شده")
    CLOSED = "CLOSED", _("بسته")


class ReservationStatus(models.TextChoices):
    CONFIRMED = "CONFIRMED", _("رزرو شده")
    CANCELLED = "CANCELLED", _("لغو شده")
    COMPLETED = "COMPLETED", _("پایان یافته")


class SupportTicketCategory(models.TextChoices):
    PARKING_QUOTA = "PARKING_QUOTA", _("اعتراض به تعداد پارکینگ")
    PARKING_RESERVATION = "PARKING_RESERVATION", _("اعتراض به رزرو")
    PARKING_ISSUE = "PARKING_ISSUE", _("مشکل جایگاه پارک")
    OTHER = "OTHER", _("سایر")


class ResidentStatusChoices(models.TextChoices):
    PENDING = "PENDING", _("در انتظار تایید")
    APPROVED = "APPROVED", _("تایید شده")
    REJECTED = "REJECTED", _("رد شده")
    LEFT = "LEFT", _("تخلیه کرده/خارج شده")


class ResidentRoleChoices(models.TextChoices):
    OWNER = "OWNER", _("مالک")
    TENANT = "TENANT", _("مستاجر")
    MANAGER = "MANAGER", _("مدیر ساختمان")


class FlagReasonChoices(models.TextChoices):
    INAPPROPRIATE_BEHAVIOR = "INAPPROPRIATE_BEHAVIOR", _("رفتار نامناسب")
    FRAUD = "FRAUD", _("کلاهبرداری")
    NOISE = "NOISE", _("سر و صدا")
    SECURITY_ISSUE = "SECURITY_ISSUE", _("مشکل امنیتی")
    POOR_MANAGEMENT = "POOR_MANAGEMENT", _("مدیریت ضعیف")
    OTHER = "OTHER", _("سایر")


class SeverityChoices(models.IntegerChoices):
    LOW = 1, _("کم")
    MEDIUM = 2, _("متوسط")
    HIGH = 3, _("زیاد")
    CRITICAL = 4, _("بحرانی")


class BuildingPeriodChoices(models.TextChoices):
    MONTH = "month", _("ماهانه")
    YEAR = "year", _("سالانه")


class RedFlag(ModifyMixin, SoftDeleteMixin):
    """هشدار/تخلف قابل اعمال روی هر موجودیت (کاربر، ساختمان، محله)"""

    reporter_user_id = models.BigIntegerField(
        db_index=True, verbose_name=_("شناسه گزارش‌دهنده")
    )
    building = models.ForeignKey(
        "Building", on_delete=models.DO_NOTHING, related_name="red_flags"
    )

    reason = models.CharField(max_length=30, choices=FlagReasonChoices.choices)
    severity = models.PositiveSmallIntegerField(choices=SeverityChoices.choices)
    description = models.TextField(blank=True, null=True)

    # وضعیت بررسی
    is_reviewed = models.BooleanField(default=False)
    is_valid = models.BooleanField(null=True, blank=True)  # تایید یا رد توسط ادمین
    reviewed_by_user_id = models.BigIntegerField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "red_flag"
        verbose_name = _("گزارش")
        verbose_name_plural = _("گزارش ها")


class Neighborhood(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    """محله"""

    name = models.CharField(_("نام محله"), max_length=255)
    lat = models.CharField(max_length=30)
    lng = models.CharField(max_length=30)

    class Meta:
        db_table = "neighborhood"
        verbose_name = _("همسایه")
        verbose_name_plural = _("همسایه ها")


class Building(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    """ساختمان"""

    name = models.CharField(
        max_length=150, verbose_name=_("نام ساختمان/مجتمع"), db_index=True
    )
    creator_user_id = models.BigIntegerField(
        verbose_name=_("شناسه کاربر ایجادکننده"),
        db_index=True,
        help_text=_("شناسه کاربر ایجادکننده"),
    )

    # تفکیک محله و شهر بدون FK مستقیم به اپ مکان
    city_id = models.IntegerField(verbose_name=_("شناسه شهر"), db_index=True)

    neighborhood = models.ForeignKey(
        Neighborhood, on_delete=models.DO_NOTHING, related_name="neighbor_buildings", blank=True, null=True
    )

    address = models.CharField(verbose_name=_("آدرس"), max_length=255)
    postal_code = models.CharField(
        verbose_name=_("کد پستی"), max_length=20, blank=True, null=True
    )
    latitude = models.CharField(
        verbose_name=_("عرض جغرافیایی"),
        max_length=18,
        blank=True,
        null=True,
    )
    longitude = models.CharField(
        verbose_name=_("طول جغرافیایی"),
        max_length=18,
        blank=True,
        null=True,
    )

    total_floors = models.PositiveSmallIntegerField(
        verbose_name=_("تعداد طبقات"), default=1
    )
    total_units = models.PositiveSmallIntegerField(
        verbose_name=_("تعداد واحدها"), default=1
    )
    rules_text = models.TextField(
        verbose_name=_("قوانین ساختمان"), blank=True, null=True
    )
    is_accept = models.BooleanField(
        default=False, db_default=False, verbose_name=_("ساختمان مورد تایید هست یا خیر")
    )

    class Meta:
        db_table = "building"
        verbose_name = _("ساختمان")
        verbose_name_plural = _("ساختمان‌ها")

    # def __str__(self):
    #     return self.name


class BuildingUnit(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    """واحدها"""

    building = models.ForeignKey(
        Building,
        verbose_name=_("ساختمان"),
        on_delete=models.DO_NOTHING,
        related_name="units",
    )
    unit_number = models.CharField(verbose_name=_("شماره یا نام واحد"), max_length=20)
    floor = models.SmallIntegerField(verbose_name=_("طبقه"), default=1)
    area_sqm = models.CharField(
        verbose_name=_("متراژ واحد (مترمربع)"),
        max_length=6,
        # decimal_places=2,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "building_unit"
        verbose_name = _("واحد ساختمان")
        verbose_name_plural = _("واحدهای ساختمان")

    # def __str__(self):
    #     return f"{self.building.name} - واحد {self.unit_number}"


class BuildingMembership(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    """افراد عضو شده درون هر واحد"""

    building = models.ForeignKey(
        Building,
        verbose_name=_("ساختمان"),
        on_delete=models.DO_NOTHING,
        related_name="memberships",
    )  # TODO, remove field
    unit = models.ForeignKey(
        BuildingUnit,
        verbose_name=_("واحد"),
        on_delete=models.DO_NOTHING,
        related_name="residents",
        null=True,
        blank=True,
    )
    user_id = models.BigIntegerField(
        verbose_name=_("شناسه کاربر ساکن"),
        db_index=True,
        help_text=_("شناسه کاربر ساکن"),
    )

    role = models.CharField(
        verbose_name=_("نقش ساکن"),
        max_length=20,
        choices=ResidentRoleChoices.choices,
        default=ResidentRoleChoices.TENANT,
    )
    status = models.CharField(
        verbose_name=_("وضعیت عضویت"),
        max_length=20,
        choices=ResidentStatusChoices.choices,
        default=ResidentStatusChoices.PENDING,
    )
    approved_by_user_id = models.BigIntegerField(
        verbose_name=_("شناسه کاربر تاییدکننده"),
        null=True,
        blank=True,
    )
    approved_at = models.DateTimeField(
        verbose_name=_("تاریخ و زمان تایید"),
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "building_membership"
        verbose_name = _("عضویت ساختمان")
        verbose_name_plural = _("عضویت‌های ساختمان")
        indexes = [
            models.Index(fields=["user_id", "building_id"]),
        ]

    # def __str__(self):
    #     return f"کاربر {self.user_id} - ساختمان {self.building_id} ({self.get_role_display()})"


class BuildingParkingSetting(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    """تنظیم پارکینگ ساختمان؛ مهمان جدا از سهمیهٔ ثابت واحدهاست."""

    unit = models.OneToOneField(
        "BuildingUnit",
        on_delete=models.DO_NOTHING,
        related_name="parking_setting",
        null=True,  # TODO, when clean migration remove this field null
    )
    default_spots_per_unit = models.PositiveSmallIntegerField(
        default=1,
        verbose_name=_("سهمیه پیش‌فرض هر واحد"),
    )
    guest_spot_count = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_("تعداد جایگاه مهمان"),
        help_text=_("فقط مدیر ساختمان این عدد را عوض می‌کند."),
    )

    class Meta:
        db_table = "building_parking_setting"
        verbose_name = _("تنظیم پارکینگ")
        verbose_name_plural = _("تنظیم‌های پارکینگ")


class ParkingReservation(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    """
    رزرو یک جایگاه در یک بازه.
    period از جنس tstzrange است تا دو رزرو فعال روی یک اسپات هم‌پوشانی نداشته باشند.
    """

    unit = models.ForeignKey(
        "BuildingUnit",
        on_delete=models.DO_NOTHING,
        related_name="parking_reservations",
        null=True,  # TODO, when clean migration remove attribute null
    )
    reserver_user_id = models.BigIntegerField(db_index=True)
    period = DateTimeRangeField(verbose_name=_("بازه رزرو"))
    status = models.CharField(
        max_length=20,
        choices=ReservationStatus.choices,
        default=ReservationStatus.CONFIRMED,
        db_index=True,
    )
    note = models.CharField(max_length=255, blank=True, null=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    is_guest = models.BooleanField(_("رزرو برای مهمان"), default=False)

    class Meta:
        db_table = "parking_reservation"
        verbose_name = _("رزرو پارکینگ")
        verbose_name_plural = _("رزروهای پارکینگ")


class SupportTicket(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    """مسیر پشتیبان؛ وابسته به تأیید یا حتی پاسخ مدیر نیست."""

    requester_user_id = models.BigIntegerField(db_index=True)
    unit = models.ForeignKey(
        "BuildingUnit",
        on_delete=models.DO_NOTHING,
        related_name="support_tickets",
        null=True,
        blank=True,
    )
    category = models.CharField(max_length=30, choices=SupportTicketCategory.choices)
    subject = models.CharField(max_length=160)
    status = models.CharField(
        max_length=20,
        choices=SupportTicketStatus.choices,
        default=SupportTicketStatus.OPEN,
        db_index=True,
    )
    assigned_staff_user_id = models.BigIntegerField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "support_ticket"
        verbose_name = _("تیکت پشتیبانی")
        verbose_name_plural = _("تیکت‌های پشتیبانی")


class SupportTicketMessage(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    ticket = models.ForeignKey(
        SupportTicket, on_delete=models.DO_NOTHING, related_name="messages"
    )
    author_user_id = models.BigIntegerField(db_index=True)
    body = models.TextField()

    class Meta:
        db_table = "support_ticket_message"
        verbose_name = _("پیام تیکت")
        verbose_name_plural = _("پیام‌های تیکت")


class BuildingChargePeriod(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    title = models.CharField(max_length=120)
    due_date = models.DateField()
    period_type = models.CharField(
        max_length=10,
        choices=BuildingPeriodChoices.choices,
        default=BuildingPeriodChoices.MONTH,
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "building_charge_period"
        verbose_name = _("دوره های شارژ ساختمان")
        verbose_name_plural = _("دوره های شارژ ساختمان")


class UnitCharge(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    period = models.ForeignKey(
        BuildingChargePeriod, on_delete=models.DO_NOTHING, related_name="unit_charges"
    )
    unit_id = models.BigIntegerField(db_index=True)
    billed_user_id = models.BigIntegerField(
        db_index=True, help_text=_("ساکنی که باید بپردازد")
    )
    amount = models.FloatField(default=0, db_default=0)
    paid_amount = models.FloatField(default=0, db_default=0)
    status = models.CharField(
        max_length=20, choices=UnitChargeStatus.choices, default=UnitChargeStatus.UNPAID
    )
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "unit_charge"
