# api/v1/user/ticket/selector.py
from django.shortcuts import get_object_or_404

from api.utils.exceptions import ObjectNotFound
from apps.ticket_app.models import SupportTicket, SupportTicketMessage


def check_ticket_subject_selector(*, subject_id: int):
    """تیکت وجود دارد یا خیر"""
    try:
        get_obj = get_object_or_404(SupportTicket, id=subject_id, is_active=True)
        return get_obj
    except SupportTicket.DoesNotExist:
        raise ObjectNotFound("subject ticket_id not found")


def subject_ticket_list_selector(*, unit_id: int, user_id: int):
    """نمایش لیست تیکت ها"""
    return SupportTicket.objects.filter(
        unit_id=unit_id, requester_user_id=user_id, is_active=True
    )


def message_ticket_list_selector(*, ticket_id: int):
    """نمایش پیام های تیکت"""
    return SupportTicketMessage.objects.filter(ticket_id=ticket_id)
