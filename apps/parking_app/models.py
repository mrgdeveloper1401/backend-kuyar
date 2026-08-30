from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core_app.models import ModifyMixin, ActiveMixin, SoftDeleteMixin


class ReservationStatusChoices(models.TextChoices):
    PENDING_PAYMENT = "PENDING_PAYMENT", _("در انتظار پرداخت")
    CONFIRMED = "CONFIRMED", _("قطعی شده")
    CANCELLED = "CANCELLED", _("لغو شده")
    COMPLETED = "COMPLETED", _("پایان یافته")


class ParkingSlot(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    building_id = models.BigIntegerField(db_index=True)
    owner_user_id = models.BigIntegerField(
        db_index=True, help_text=_("مالک یا واحد مالک این جایگاه")
    )
    unit_id = models.BigIntegerField(null=True, blank=True)

    slot_number = models.CharField(max_length=50, verbose_name=_("شماره جای پارک"))
    is_rentable = models.BooleanField(
        default=False, verbose_name=_("قابل اجاره موقت به دیگران")
    )
    hourly_rate = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=0,
        help_text=_("مبلغ بر حسب ریال/تومان"),
    )

    class Meta:
        db_table = "parking_slot"


class ParkingReservation(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    slot = models.ForeignKey(
        ParkingSlot, on_delete=models.DO_NOTHING, related_name="reservations"
    )
    reserver_user_id = models.BigIntegerField(db_index=True)

    start_time = models.DateTimeField(db_index=True)
    end_time = models.DateTimeField(db_index=True)

    total_amount = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    penalty_amount = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=0,
        help_text=_("مبلغ جریمه تاخیر یا لغو"),
    )

    status = models.CharField(
        max_length=20,
        choices=ReservationStatusChoices.choices,
        default=ReservationStatusChoices.PENDING_PAYMENT,
    )
    payment_id = models.BigIntegerField(null=True, blank=True, db_index=True)

    class Meta:
        db_table = "parking_reservation"
        indexes = [
            models.Index(fields=["slot", "start_time", "end_time"]),
            models.Index(fields=["reserver_user_id", "status"]),
        ]
