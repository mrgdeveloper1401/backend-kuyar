from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core_app.models import ModifyMixin, ActiveMixin, SoftDeleteMixin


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
    name = models.CharField(_("نام محله"), max_length=255)
    lat = models.CharField(max_length=30)
    lng = models.CharField(max_length=30)

    class Meta:
        db_table = "neighborhood"
        verbose_name = _("همسایه")
        verbose_name_plural = _("همسایه ها")


class Building(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    name = models.CharField(max_length=150, verbose_name=_("نام ساختمان/مجتمع"))
    creator_user_id = models.BigIntegerField(
        verbose_name=_("شناسه کاربر ایجادکننده"),
        db_index=True,
        help_text=_("شناسه کاربر ایجادکننده"),
    )

    # تفکیک محله و شهر بدون FK مستقیم به اپ مکان
    city_id = models.IntegerField(verbose_name=_("شناسه شهر"), db_index=True)

    neighborhood = models.ForeignKey(
        Neighborhood, on_delete=models.DO_NOTHING, related_name="neighbor_buildings"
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

    class Meta:
        db_table = "building"
        verbose_name = _("ساختمان")
        verbose_name_plural = _("ساختمان‌ها")

    def __str__(self):
        return self.name


class BuildingUnit(ModifyMixin, ActiveMixin, SoftDeleteMixin):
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
        # unique_together = ("building", "unit_number")

    def __str__(self):
        return f"{self.building.name} - واحد {self.unit_number}"


class BuildingMembership(ModifyMixin, ActiveMixin, SoftDeleteMixin):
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

    def __str__(self):
        return f"کاربر {self.user_id} - ساختمان {self.building_id} ({self.get_role_display()})"
