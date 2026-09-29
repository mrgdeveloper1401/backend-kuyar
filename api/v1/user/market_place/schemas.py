from datetime import datetime
from typing import Optional

from ninja import ModelSchema, Schema
from pydantic import ConfigDict

from apps.marketplace_app.models import (
    LocalServiceCategory,
    LocalBusiness,
    BusinessPortfolioItem,
    ServiceConversation,
    ServiceMessage,
    ServiceRequest,
    NeighborhoodNeighbor,
)


class LocalServiceCategorySchema(ModelSchema):
    class Meta:
        model = LocalServiceCategory
        fields = ("id", "title", "slug", "parent", "created_at", "updated_at")


class LocalBusinessSchema(ModelSchema):
    class Meta:
        model = LocalBusiness
        exclude = ("is_active", "is_deleted", "deleted_at")


class LocalBusinessCreateSchema(ModelSchema):
    class Meta:
        model = LocalBusiness
        fields = (
            "neighborhood_id",
            "category",
            "title",
            "description",
            "poster",
            "cover_images",
        )


class LocalBusinessUpdateSchema(Schema):
    """برای آپدیت جزئی (PATCH) - تمام فیلدها اختیاری"""

    neighborhood_id: Optional[int] = None
    category: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    poster: Optional[dict] = None
    cover_images: Optional[list] = None


class BusinessPortfolioItemSchema(ModelSchema):
    class Meta:
        model = BusinessPortfolioItem
        exclude = ("is_active", "is_deleted", "deleted_at")


class ServiceConversationSchema(ModelSchema):
    class Meta:
        model = ServiceConversation
        exclude = ("is_active", "is_deleted", "deleted_at")


class ServiceMessageSchema(ModelSchema):
    class Meta:
        model = ServiceMessage
        exclude = ("is_active", "is_deleted", "deleted_at")


class ServiceMessageDataSchema(Schema):
    body: str
    quoted_price: Optional[float]


class ServiceRequestSchema(ModelSchema):
    class Meta:
        model = ServiceRequest
        exclude = ("is_active", "is_deleted", "deleted_at")


class ServiceRequestCreateSchema(Schema):
    neighborhood_id: int
    description: str
    agreed_price: float


class ServiceRequestDecisionSchema(Schema):
    rejected_reason: str = ""


class ScheduleProposalCreateSchema(Schema):
    kind: str  # INITIAL | CHANGE
    starts_at: datetime
    ends_at: datetime
    detail: str = ""


class ScheduleProposalDecisionSchema(Schema):
    accept: bool


class ServiceReviewCreateSchema(Schema):
    target: str  # BUSINESS | RESIDENT
    rating: int
    comment: str = ""


class BusinessReferralCreateSchema(Schema):
    referred_user_id: int


class NeighborhoodNeighborSchema(ModelSchema):
    class Meta:
        model = NeighborhoodNeighbor
        exclude = ("is_deleted", "deleted_at", "is_active")


class NeighborhoodNeighborCreateSchema(Schema):
    neighborhood_id: int
    neighbor_neighborhood_id: int
