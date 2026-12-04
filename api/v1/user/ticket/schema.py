# api/v1/user/ticket/schema.py
from ninja import ModelSchema

from apps.ticket_app.models import SupportTicket, SupportTicketMessage


class SupportTicketCreateSchema(ModelSchema):
    class Meta:
        model = SupportTicket
        fields = ("category", "subject")


class SupportTicketOutSchema(ModelSchema):
    class Meta:
        model = SupportTicket
        exclude = ("is_deleted", "deleted_at", "is_active")


class SupportTicketMessageCreateSchema(ModelSchema):
    class Meta:
        model = SupportTicketMessage
        fields = ("body",)


class SupportTicketMessageOutSchema(ModelSchema):
    class Meta:
        model = SupportTicketMessage
        exclude = ("is_deleted", "deleted_at", "is_active")
