# apps/ticket/models.py
from django.db import models

from django.utils.translation import gettext_lazy as _
from apps.core_app.models import ModifyMixin, SoftDeleteMixin, ActiveMixin


class SupportTicketCategory(models.TextChoices):
    PARKING_QUOTA = "PARKING_QUOTA", _("اعتراض به تعداد پارکینگ")
    PARKING_RESERVATION = "PARKING_RESERVATION", _("اعتراض به رزرو")
    PARKING_ISSUE = "PARKING_ISSUE", _("مشکل جایگاه پارک")
    BUILDING = "BUILDING", _("مشکلات مربوط به ساختمان")
    OTHER = "OTHER", _("سایر")


class SupportTicketStatus(models.TextChoices):
    OPEN = "OPEN", _("باز")
    IN_PROGRESS = "IN_PROGRESS", _("در حال بررسی")
    WAITING_USER = "WAITING_USER", _("منتظر کاربر")
    RESOLVED = "RESOLVED", _("حل شده")
    CLOSED = "CLOSED", _("بسته")


class SupportTicket(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    """مسیر پشتیبان؛ وابسته به تأیید یا حتی پاسخ مدیر نیست."""

    requester_user_id = models.BigIntegerField(db_index=True)
    category = models.CharField(max_length=30, choices=SupportTicketCategory.choices)
    subject = models.CharField(max_length=160)
    status = models.CharField(
        max_length=20,
        choices=SupportTicketStatus.choices,
        default=SupportTicketStatus.OPEN,
        db_index=True,
    )
    # assigned_staff_user_id = models.BigIntegerField(null=True, blank=True)
    # resolved_at = models.DateTimeField(null=True, blank=True)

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
