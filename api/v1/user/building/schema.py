from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from ninja import Schema, ModelSchema
from pydantic import Field

from apps.building_app.models import (
    ResidentRoleChoices,
    ResidentStatusChoices,
    FlagReasonChoices,
    SeverityChoices,
    BuildingParkingSetting,
    SupportTicket,
    SupportTicketMessage,
    ParkingReservation,
    UnitCharge,
)


# ---------------------------------------------------------
# Unit Schemas
# ---------------------------------------------------------
class BuildingUnitIn(Schema):
    unit_number: str = Field(..., max_length=20, description="شماره یا نام واحد")
    floor: int = Field(default=1, description="طبقه")
    area_sqm: Optional[Decimal] = Field(None, description="متراژ بر حسب متر مربع")


class BuildingUnitOut(Schema):
    id: int
    building_id: int
    unit_number: str
    floor: int
    area_sqm: Optional[str] = None
    created_at: datetime


class BulkUnitCreateIn(Schema):
    units: List[BuildingUnitIn]


# ---------------------------------------------------------
# Building Schemas
# ---------------------------------------------------------
class BuildingCreateIn(Schema):
    name: str = Field(..., max_length=150)
    city_id: int
    neighborhood_id: int
    address: str = Field(..., max_length=255)
    postal_code: Optional[str] = Field(None, max_length=20)
    latitude: Optional[str]
    longitude: Optional[str]
    total_floors: int = Field(default=1, ge=1)
    total_units: int = Field(default=1, ge=1)
    rules_text: Optional[str] = None


class BuildingUpdateIn(Schema):
    name: Optional[str] = Field(None, max_length=150)
    address: Optional[str] = Field(None, max_length=255)
    postal_code: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    total_floors: Optional[int] = Field(None, ge=1)
    total_units: Optional[int] = Field(None, ge=1)
    rules_text: Optional[str] = None
    neighborhood_id: Optional[int] = None


class BuildingListOut(Schema):
    id: int
    name: str
    city_id: int
    # neighborhood_id: int
    address: str
    total_units: int
    created_at: datetime


class BuildingDetailOut(Schema):
    id: int
    name: str
    creator_user_id: int
    city_id: int
    neighborhood_id: int
    address: str
    postal_code: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    total_floors: int
    total_units: int
    rules_text: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------
# Membership Schemas
# ---------------------------------------------------------
class JoinBuildingIn(Schema):
    unit_id: Optional[int] = Field(None, description="شناسه واحد انتخابی")
    role: ResidentRoleChoices = Field(
        default=ResidentRoleChoices.TENANT, description="نقش ساکن (مالک یا مستاجر)"
    )


class MembershipStatusUpdateIn(Schema):
    status: ResidentStatusChoices = Field(..., description="APPROVED یا REJECTED")


class BuildingMembershipOut(Schema):
    id: int
    building_id: int
    unit_id: Optional[int] = None
    unit_number: Optional[str] = None
    user_id: int
    role: str
    status: str
    approved_by_user_id: Optional[int] = None
    approved_at: Optional[datetime] = None
    created_at: datetime


class UserBuildingMembershipOut(Schema):
    membership_id: int
    role: str
    status: str
    building: BuildingListOut
    unit_number: Optional[str] = None


class MessageOut(Schema):
    message: str


class RedFlagCreateSchema(Schema):
    building_id: int
    reason: FlagReasonChoices
    severity: SeverityChoices
    description: Optional[str] = None


class RedFlagListSchema(Schema):
    id: int
    reporter_user_id: int
    reason: str
    severity: int
    description: Optional[str]
    is_reviewed: bool
    is_valid: Optional[bool]
    reviewed_at: Optional[datetime]


class BuildingParkingSettingSchema(ModelSchema):
    class Meta:
        model = BuildingParkingSetting
        fields = ("id", "unit", "default_spots_per_unit", "guest_spot_count")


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


class ParkingReservationCreateSchema(Schema):
    starts_at: datetime
    ends_at: datetime
    note: str | None = None
    is_guest: bool


class ParkingReservationOutSchema(ModelSchema):
    starts_at: datetime
    ends_at: datetime

    class Meta:
        model = ParkingReservation
        exclude = ("is_deleted", "deleted_at", "is_active", "period")

    @staticmethod
    def resolve_starts_at(obj):
        return obj.period.lower

    @staticmethod
    def resolve_ends_at(obj):
        return obj.period.upper


class UnitChargeSchema(ModelSchema):
    class Meta:
        model = UnitCharge
        exclude = ("is_deleted", "deleted_at")
