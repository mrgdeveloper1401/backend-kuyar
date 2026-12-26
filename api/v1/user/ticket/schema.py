# api/v1/user/ticket/schema.py
from typing import Optional, Literal

from ninja import ModelSchema, Schema
from pydantic import Field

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


class SupportTicketUpdateSchema(Schema):
    subject: Optional[str] = Field(None, max_length=160)
    category: (
        Literal[
            "PARKING_QUOTA", "PARKING_RESERVATION", "PARKING_ISSUE", "BUILDING", "OTHER"
        ]
        | None
    ) = None


class UpdateSubjectTicketSchema(ModelSchema):
    class Meta:
        model = SupportTicket
        fields = ("subject", "category")
