from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Avg
from django.utils import timezone

from api.utils.exceptions import ObjectNotFound, PermissionDenied, ValidationError
from api.v1.user.building.selectors import check_neighborhood_selector
from api.v1.user.market_place.schemas import (
    ServiceMessageDataSchema,
    ServiceRequestCreateSchema,
    LocalBusinessCreateSchema,
    NeighborhoodNeighborCreateSchema,
)
from api.v1.user.market_place.selectors import (
    check_business,
    check_conversation_selector,
    category_detail_selector,
)
from apps.marketplace_app.models import (
    ServiceConversation,
    ServiceMessage,
    ServiceRequest,
    RequestStatus,
    ScheduleProposal,
    LocalBusiness,
    ServiceReview,
    BusinessReferral,
    NeighborhoodNeighbor,
)


TOP_MIN_AVG = Decimal("4.5")
TOP_MIN_COUNT = 5
NEIGHBOR_MIN_AVG = Decimal("4")


def _lock_request(*, request_id: int) -> ServiceRequest:
    try:
        return (
            ServiceRequest.objects.select_for_update()
            .select_related("business")  # TODO, better join
            .get(id=request_id, is_active=True)
        )
    except ServiceRequest.DoesNotExist:
        raise ObjectNotFound()


def _is_business_owner(req: ServiceRequest, user_id: int) -> bool:
    return req.business.owner_user_id == user_id


def _is_requester(req: ServiceRequest, user_id: int) -> bool:
    return req.requester_user_id == user_id


def _assert_party(req: ServiceRequest, user_id: int) -> None:
    if not (_is_business_owner(req, user_id) or _is_requester(req, user_id)):
        raise PermissionDenied()


def create_services_conversation(
    *, business_id: int, user_id: int
) -> ServiceConversation:
    """درخواست ایجاد مکالمه"""
    # check business
    check_business(business_id=business_id)

    return ServiceConversation.objects.create(
        business_id=business_id, resident_user_id=user_id
    )


# 1) قبول / رد
@transaction.atomic
def decide_service_request(
    *, request_id: int, owner_user_id: int, accept: bool, rejected_reason: str = ""
) -> ServiceRequest:
    req = _lock_request(request_id=request_id)
    if not _is_business_owner(req, owner_user_id):
        raise PermissionDenied("فقط صاحب کسب‌وکار می‌تواند تصمیم بگیرد")
    if req.status != RequestStatus.SUBMITTED:
        raise ValidationError("فقط درخواست ثبت‌شده قابل قبول یا رد است")

    if accept:
        req.status = RequestStatus.ACCEPTED
        req.rejected_reason = ""
    else:
        req.status = RequestStatus.REJECTED
        req.rejected_reason = rejected_reason
    req.save(update_fields=["status", "rejected_reason", "updated_at"])
    return req


# 2) پیشنهاد زمان + تأیید طرف مقابل
@transaction.atomic
def create_schedule_proposal(
    *, request_id: int, user_id: int, kind: str, starts_at, ends_at, detail: str = ""
) -> ScheduleProposal:
    if starts_at >= ends_at:
        raise ValidationError("زمان شروع باید قبل از پایان باشد")
    if kind not in (ScheduleProposal.Kind.INITIAL, ScheduleProposal.Kind.CHANGE):
        raise ValidationError("نوع پیشنهاد نامعتبر است")

    req = _lock_request(request_id=request_id)
    _assert_party(req, user_id)

    if kind == ScheduleProposal.Kind.INITIAL:
        if not _is_business_owner(req, user_id):
            raise PermissionDenied("زمان اولیه را فقط کسب‌وکار پیشنهاد می‌دهد")
        if req.status != RequestStatus.ACCEPTED:
            raise ValidationError("درخواست هنوز پذیرفته نشده")
    else:
        if req.status not in (RequestStatus.SCHEDULED, RequestStatus.CHANGE_PENDING):
            raise ValidationError("هنوز زمانی ثبت نشده که تغییر داده شود")

    if ScheduleProposal.objects.filter(
        request=req, status=ScheduleProposal.ProposalStatus.PENDING
    ).exists():
        raise ValidationError("یک پیشنهاد در انتظار تأیید وجود دارد")

    proposal = ScheduleProposal.objects.create(
        request=req,
        proposed_by_user_id=user_id,
        kind=kind,
        starts_at=starts_at,
        ends_at=ends_at,
        detail=detail,
    )
    if kind == ScheduleProposal.Kind.CHANGE:
        req.status = RequestStatus.CHANGE_PENDING
        req.save(update_fields=["status", "updated_at"])
    return proposal


@transaction.atomic
def decide_schedule_proposal(
    *, proposal_id: int, user_id: int, accept: bool
) -> ScheduleProposal:
    try:
        proposal = (
            ScheduleProposal.objects.select_for_update()
            .select_related("request__business")
            .get(id=proposal_id)
        )
    except ScheduleProposal.DoesNotExist:
        raise ValidationError("پیشنهاد پیدا نشد")

    req = ServiceRequest.objects.select_for_update().get(id=proposal.request_id)
    _assert_party(req, user_id)
    if proposal.proposed_by_user_id == user_id:
        raise PermissionDenied("پیشنهاددهنده نمی‌تواند پیشنهاد خودش را تأیید کند")
    if proposal.status != ScheduleProposal.ProposalStatus.PENDING:
        raise ValidationError("این پیشنهاد قبلاً تعیین تکلیف شده")

    if not accept:
        proposal.status = ScheduleProposal.ProposalStatus.REJECTED
        proposal.save(update_fields=["status", "updated_at"])
        if req.status == RequestStatus.CHANGE_PENDING:
            req.status = RequestStatus.SCHEDULED
            req.save(update_fields=["status", "updated_at"])
        return proposal

    proposal.status = ScheduleProposal.ProposalStatus.ACCEPTED
    proposal.save(update_fields=["status", "updated_at"])
    req.scheduled_start = proposal.starts_at
    req.scheduled_end = proposal.ends_at
    req.status = RequestStatus.SCHEDULED
    req.save(update_fields=["scheduled_start", "scheduled_end", "status", "updated_at"])
    return proposal


# 3) تأیید دوطرفه تکمیل
@transaction.atomic
def confirm_completion(*, request_id: int, user_id: int) -> ServiceRequest:
    req = _lock_request(request_id=request_id)
    _assert_party(req, user_id)
    if req.status not in (RequestStatus.SCHEDULED, RequestStatus.AWAITING_COMPLETION):
        raise ValidationError("این درخواست هنوز قابل تکمیل نیست")

    now = timezone.now()
    if _is_requester(req, user_id):
        if req.requester_completed_at:
            raise ValidationError("شما قبلاً تکمیل را تأیید کرده‌اید")
        req.requester_completed_at = now
    else:
        if req.business_completed_at:
            raise ValidationError("کسب‌وکار قبلاً تکمیل را تأیید کرده")
        req.business_completed_at = now

    if req.requester_completed_at and req.business_completed_at:
        req.status = RequestStatus.COMPLETED
        req.completed_at = now
    else:
        req.status = RequestStatus.AWAITING_COMPLETION

    req.save(
        update_fields=[
            "requester_completed_at",
            "business_completed_at",
            "status",
            "completed_at",
            "updated_at",
        ]
    )
    return req


def _refresh_business_score(business: LocalBusiness) -> None:
    agg = ServiceReview.objects.filter(
        request__business_id=business.id,
        target=ServiceReview.Target.BUSINESS,
    ).aggregate(avg=Avg("rating"), count=Count("id"))
    avg = Decimal(str(agg["avg"] or 0)).quantize(Decimal("0.01"))
    count = agg["count"] or 0
    business.rating_avg = avg
    business.rating_count = count
    business.is_top_neighborhood = avg >= TOP_MIN_AVG and count >= TOP_MIN_COUNT
    business.discoverable_in_neighbors = avg >= NEIGHBOR_MIN_AVG and count >= 1
    business.save(
        update_fields=[
            "rating_avg",
            "rating_count",
            "is_top_neighborhood",
            "discoverable_in_neighbors",
            "updated_at",
        ]
    )


# 4) نظر + آپدیت امتیاز
@transaction.atomic
def create_service_review(
    *, request_id: int, user_id: int, target: str, rating: int, comment: str = ""
) -> ServiceReview:
    if rating < 1 or rating > 5:
        raise ValidationError("امتیاز باید بین ۱ تا ۵ باشد")
    if target not in (ServiceReview.Target.BUSINESS, ServiceReview.Target.RESIDENT):
        raise ValidationError("هدف نظر نامعتبر است")

    req = _lock_request(request_id=request_id)
    _assert_party(req, user_id)
    if req.status != RequestStatus.COMPLETED:
        raise ValidationError("فقط بعد از تکمیل می‌توان نظر داد")

    if target == ServiceReview.Target.BUSINESS and not _is_requester(req, user_id):
        raise PermissionDenied("فقط درخواست‌دهنده به کسب‌وکار امتیاز می‌دهد")
    if target == ServiceReview.Target.RESIDENT and not _is_business_owner(req, user_id):
        raise PermissionDenied("فقط کسب‌وکار به ساکن امتیاز می‌دهد")

    if ServiceReview.objects.filter(
        request=req, reviewer_user_id=user_id, target=target
    ).exists():
        raise ValidationError("برای این درخواست قبلاً نظر داده‌اید")

    review = ServiceReview.objects.create(
        request=req,
        reviewer_user_id=user_id,
        target=target,
        rating=rating,
        comment=comment,
    )
    if target == ServiceReview.Target.BUSINESS:
        _refresh_business_score(req.business)
    return review


# 6) رفرال
@transaction.atomic
def create_business_referral(
    *, business_id: int, referrer_user_id: int, referred_user_id: int
) -> BusinessReferral:
    if referrer_user_id == referred_user_id:
        raise ValidationError("نمی‌توانید خودتان را معرفی کنید")
    try:
        business = LocalBusiness.objects.select_for_update().get(
            id=business_id, is_active=True, status="ACTIVE"
        )
    except LocalBusiness.DoesNotExist:
        raise ObjectNotFound("کسب‌وکار پیدا نشد")

    if BusinessReferral.objects.filter(
        business=business,
        referrer_user_id=referrer_user_id,
        referred_user_id=referred_user_id,
    ).exists():
        raise ValidationError("این معرفی قبلاً ثبت شده")

    return BusinessReferral.objects.create(
        business=business,
        referrer_user_id=referrer_user_id,
        referred_user_id=referred_user_id,
        points_awarded=1,
    )


def create_service_message(
    conversation_id: int, user_id: int, business_id: int, data: ServiceMessageDataSchema
) -> ServiceMessage:
    """ایجاد پیام"""
    # check conversation
    check_conversation_selector(
        conversation_id=conversation_id, user_id=user_id, business_id=business_id
    )

    payload = data.model_dump()

    return ServiceMessage.objects.create(
        conversation_id=conversation_id, author_user_id=user_id, **payload
    )


def create_services_request(
    business_id: int, user_id: int, data: ServiceRequestCreateSchema
) -> ServiceRequest:
    """درخواست کار بر روی کسب و کار"""
    # check business
    check_business(business_id=business_id)

    # check neighborhood
    # TODO, check_point for microservice
    if data.neighborhood_id:
        check_neighborhood_selector(neighborhood_id=data.neighborhood_id)

    payload = data.model_dump()

    return ServiceRequest.objects.create(
        business_id=business_id, requester_user_id=user_id, **payload
    )


def create_local_business_services(
    user_id: int, data: LocalBusinessCreateSchema
) -> LocalBusiness:
    # check neighborhood
    payload = data.model_dump()
    check_neighborhood_selector(neighborhood_id=payload["neighborhood_id"])

    # check category
    category = category_detail_selector(category_id=payload["category"])

    payload.pop("category")

    return LocalBusiness.objects.create(
        owner_user_id=user_id, category_id=category.id, **payload
    )


def update_local_business_services(
    user_id: int, local_business_id: int, data: LocalBusinessCreateSchema
) -> LocalBusiness:
    """اپدیت لوکال بیزینس"""
    payload = data.model_dump(exclude_unset=True)

    # check local_business_id
    business = check_business(business_id=local_business_id)
    if business.owner_user_id != user_id:
        raise PermissionDenied(message="شما دسترسی به تغییر دیتا رو ندارید")

    # check neighborhood
    if "neighborhood_id" in payload:
        check_neighborhood_selector(neighborhood_id=payload["neighborhood_id"])

    # check category
    if "category" in payload:
        category = category_detail_selector(category_id=payload["category"])
        payload["category_id"] = category.id
        payload.pop("category")

    for field, value in payload.items():
        setattr(business, field, value)

    business.save()

    return business


def delete_local_business_services(user_id: int, local_business_id: int):
    """حذف بیزینس"""
    # check local_business_id
    business = check_business(business_id=local_business_id)
    if business.owner_user_id != user_id:
        raise PermissionDenied(message="شما دسترسی به تغییر دیتا رو ندارید")

    business.delete()


def create_neighborhood_to_neighborhood_services(
    data: NeighborhoodNeighborCreateSchema,
) -> NeighborhoodNeighbor:
    payload = data.model_dump()

    # check neighborhood
    neighborhood_id = payload.get("neighborhood_id")
    neighborhood = check_neighborhood_selector(neighborhood_id=neighborhood_id)

    # check neighborhood_to_neighborhood
    neighborhood_to_neighborhood_field = payload.get("neighbor_neighborhood_id")
    neighborhood_to_neighborhood = check_neighborhood_selector(
        neighborhood_id=neighborhood_to_neighborhood_field
    )

    return NeighborhoodNeighbor.objects.create(
        neighborhood_id=neighborhood.id,
        neighbor_neighborhood_id=neighborhood_to_neighborhood.id,
    )
