from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core_app.models import ModifyMixin, ActiveMixin, SoftDeleteMixin


class ResidentStatusChoices(models.TextChoices):
    PENDING = 'PENDING', _('در انتظار تایید')
    APPROVED = 'APPROVED', _('تایید شده')
    REJECTED = 'REJECTED', _('رد شده')
    LEFT = 'LEFT', _('تخلیه کرده/خارج شده')


class ResidentRoleChoices(models.TextChoices):
    OWNER = 'OWNER', _('مالک')
    TENANT = 'TENANT', _('مستاجر')
    MANAGER = 'MANAGER', _('مدیر ساختمان')


class Building(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    name = models.CharField(max_length=150, verbose_name=_("نام ساختمان/مجتمع"))
    creator_user_id = models.BigIntegerField(db_index=True, help_text=_("شناسه کاربر ایجادکننده"))

    # تفکیک محله و شهر بدون FK مستقیم به اپ مکان
    city_id = models.IntegerField(db_index=True)
    neighborhood_id = models.IntegerField(db_index=True, help_text=_("شناسه محله"))

    address = models.CharField(max_length=255)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    latitude = models.DecimalField(max_digits=18, decimal_places=15, blank=True, null=True)
    longitude = models.DecimalField(max_digits=18, decimal_places=15, blank=True, null=True)

    total_floors = models.PositiveSmallIntegerField(default=1)
    total_units = models.PositiveSmallIntegerField(default=1)
    rules_text = models.TextField(blank=True, null=True, verbose_name=_("قوانین ساختمان"))

    class Meta:
        db_table = "building"
        verbose_name = _("ساختمان")
        verbose_name_plural = _("ساختمان ها")


class BuildingUnit(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    building = models.ForeignKey(Building, on_delete=models.DO_NOTHING, related_name="units")
    unit_number = models.CharField(max_length=20, verbose_name=_("شماره یا نام واحد"))
    floor = models.SmallIntegerField(default=1)
    area_sqm = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, verbose_name=_("متراژ واحد"))

    class Meta:
        db_table = "building_unit"
        unique_together = ("building", "unit_number")


class BuildingMembership(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    building = models.ForeignKey(Building, on_delete=models.DO_NOTHING, related_name="memberships")
    unit = models.ForeignKey(BuildingUnit, on_delete=models.DO_NOTHING, related_name="residents", null=True, blank=True)
    user_id = models.BigIntegerField(db_index=True, help_text=_("شناسه کاربر ساکن"))

    role = models.CharField(max_length=20, choices=ResidentRoleChoices.choices, default=ResidentRoleChoices.TENANT)
    status = models.CharField(max_length=20, choices=ResidentStatusChoices.choices,
                              default=ResidentStatusChoices.PENDING)
    approved_by_user_id = models.BigIntegerField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "building_membership"
        indexes = [
            models.Index(fields=["user_id", "building_id"]),
        ]
