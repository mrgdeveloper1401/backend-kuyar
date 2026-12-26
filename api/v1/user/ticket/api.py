# api/v1/user/ticket/api.py
from typing import List

from ninja import Router, Status
from ninja.pagination import PageNumberPagination, paginate

from api.v1.user.auth.api import extract_user_id
from api.v1.user.ticket.schema import (
    SupportTicketOutSchema,
    SupportTicketCreateSchema,
    SupportTicketMessageOutSchema,
    SupportTicketMessageCreateSchema,
    SupportTicketUpdateSchema, UpdateSubjectTicketSchema,
)
from api.v1.user.ticket.selector import (
    subject_ticket_list_selector,
    message_ticket_list_selector,
)
from api.v1.user.ticket.services import (
    create_ticket_subject_services,
    create_ticket_message_services,
    delete_ticket_id,
    update_subject_ticket,
)

ticket_router = Router(tags=["ticket"])


@ticket_router.post(
    "/create_subject_ticket/",
    response={201: SupportTicketOutSchema},
    summary="ایجاد موضوع تیکت",
)
def create_subject_ticket(request, data: SupportTicketCreateSchema):
    """
    category --> "PARKING_QUOTA", _("اعتراض به تعداد پارکینگ"), "PARKING_RESERVATION", _("اعتراض به رزرو")
     "PARKING_ISSUE", _("مشکل جایگاه پارک"), "OTHER", _("سایر"), (BUILDING, ساختمان)
    """
    user_id = extract_user_id(request=request)
    res = create_ticket_subject_services(user_id=user_id, data=data)
    return Status(201, res)


@ticket_router.delete(
    "/remove_subject_ticket/{subject_id}",
    summary="حذف موضوع تیکت",
    response={204: None},
)
def delete_subject_ticket(request, subject_id: int):
    user_id = extract_user_id(request=request)
    delete_ticket_id(user_id=user_id, subject_id=subject_id)
    return Status(204, None)


@ticket_router.patch(
    "/update_subject_ticket/{subject_id}",
    response={200: UpdateSubjectTicketSchema},
    summary="اپدیت تیکت",
)
def update_ticket(request, subject_id: int, data: SupportTicketUpdateSchema):
    payload = data.model_dump()
    user_id = extract_user_id(request=request)
    res = update_subject_ticket(user_id=user_id, subject_id=subject_id, data=payload)
    return Status(200, res)


@ticket_router.get(
    "/show_subject_ticket/",
    response={200: List[SupportTicketOutSchema]},
    summary="نمایش تیکت های کاربر",
)
@paginate(PageNumberPagination, page_size=20)
def show_subject_ticket(request):
    user_id = extract_user_id(request=request)
    res = subject_ticket_list_selector(user_id=user_id)
    return Status(200, res)


@ticket_router.post(
    "/create_subject_ticket/{subject_id}/message",
    response={201: SupportTicketMessageOutSchema},
    summary="ایجاد تیکت",
)
def create_ticket(request, subject_id: int, data: SupportTicketMessageCreateSchema):
    user_id = extract_user_id(request=request)
    res = create_ticket_message_services(
        user_id=user_id, subject_id=subject_id, data=data
    )
    return Status(201, res)


@ticket_router.get(
    "/create_subject_ticket/{subject_id}/message/",
    response={200: List[SupportTicketMessageOutSchema]},
    summary="نمایش پیام های تیکت",
)
@paginate(PageNumberPagination, page_size=20)
def message_ticket(request, subject_id: int):
    res = message_ticket_list_selector(ticket_id=subject_id)
    return Status(200, res)
