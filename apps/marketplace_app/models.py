from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core_app.models import SoftDeleteMixin, ActiveMixin, ModifyMixin


class ItemStatusChoices(models.TextChoices):
    ACTIVE = "ACTIVE", _("فعال")
    SOLD = "SOLD", _("فروخته شده")
    RESERVED = "RESERVED", _("رزرو شده")
    ARCHIVED = "ARCHIVED", _("بایگانی")


class MarketplaceCategory(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    title = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        db_table = "market_category"


class MarketplaceItem(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    seller_user_id = models.BigIntegerField(db_index=True)
    category = models.ForeignKey(
        MarketplaceCategory, on_delete=models.DO_NOTHING, null=True
    )

    neighborhood_id = models.IntegerField(db_index=True)
    building_id = models.BigIntegerField(null=True, blank=True)

    title = models.CharField(max_length=200, db_index=True)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=12, decimal_places=0, default=0, help_text=_("0 یعنی رایگان/واگذاری")
    )
    is_free = models.BooleanField(default=False)

    images = models.JSONField(default=list, blank=True)
    status = models.CharField(
        max_length=20,
        choices=ItemStatusChoices.choices,
        default=ItemStatusChoices.ACTIVE,
    )

    # مختصات جهت سرچ مکانی
    latitude = models.DecimalField(
        max_digits=18, decimal_places=15, blank=True, null=True
    )
    longitude = models.DecimalField(
        max_digits=18, decimal_places=15, blank=True, null=True
    )

    class Meta:
        db_table = "market_item"
        indexes = [
            models.Index(fields=["neighborhood_id", "status", "-created_at"]),
        ]
