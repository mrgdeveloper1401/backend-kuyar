# api/v1/user/ticket/services.py
from api.v1.user.ticket.schema import (
    SupportTicketCreateSchema,
    SupportTicketMessageCreateSchema,
)
from api.v1.user.ticket.selector import check_ticket_subject_selector
from apps.ticket_app.models import SupportTicket, SupportTicketMessage


def create_ticket_subject_services(
    *, user_id: int | None, data: SupportTicketCreateSchema
):

    payload_data = data.model_dump()
    return SupportTicket.objects.create(requester_user_id=user_id, **payload_data)


def create_ticket_message_services(
    *,
    user_id: int | None,
    subject_id: int,
    data: SupportTicketMessageCreateSchema,
):

    check_subject_ticket = check_ticket_subject_selector(subject_id=subject_id)

    payload_data = data.model_dump()
    return SupportTicketMessage.objects.create(
        author_user_id=user_id,
        ticket_id=check_subject_ticket.id,
        **payload_data,
    )
