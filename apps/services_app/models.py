from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

from apps.core_app.models import SoftDeleteMixin, ActiveMixin, ModifyMixin


class ServiceCategory(ActiveMixin, SoftDeleteMixin, ModifyMixin):
    title = models.CharField(max_length=100)
    icon_name = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = "service_category"


class ServiceProvider(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    user_id = models.BigIntegerField(unique=True, db_index=True)
    category = models.ForeignKey(ServiceCategory, on_delete=models.DO_NOTHING)
    business_name = models.CharField(max_length=150)
    description = models.TextField()
    phone = models.CharField(max_length=20)

    # داده مکانی
    latitude = models.DecimalField(max_digits=18, decimal_places=15)
    longitude = models.DecimalField(max_digits=18, decimal_places=15)
    service_radius_km = models.PositiveSmallIntegerField(default=5)

    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0)
    total_reviews = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "service_provider"


class ServiceReview(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    provider = models.ForeignKey(
        ServiceProvider, on_delete=models.CASCADE, related_name="reviews"
    )
    reviewer_user_id = models.BigIntegerField(db_index=True)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "service_review"
        unique_together = ("provider", "reviewer_user_id")
