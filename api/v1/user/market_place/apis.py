from typing import List

from ninja import Status
from ninja.pagination import paginate, PageNumberPagination
from ninja.router import Router

from api.v1.user.auth.api import extract_user_id
from api.v1.user.market_place.schemas import (
    LocalServiceCategorySchema,
    LocalBusinessSchema,
    BusinessPortfolioItemSchema,
    ServiceConversationSchema,
    ServiceMessageSchema,
    ServiceMessageDataSchema,
    ServiceRequestSchema,
    ServiceRequestCreateSchema,
    ServiceRequestDecisionSchema,
    ScheduleProposalCreateSchema,
    ScheduleProposalDecisionSchema,
    ServiceReviewCreateSchema,
    BusinessReferralCreateSchema,
    LocalBusinessCreateSchema,
    LocalBusinessUpdateSchema,
    NeighborhoodNeighborSchema,
    NeighborhoodNeighborCreateSchema,
)
from api.v1.user.market_place.selectors import (
    category_selector,
    category_detail_selector,
    local_business_selector,
    local_business_detail_selector,
    local_business_list_selector,
    detail_local_business_selector,
    business_conversation_list_selector,
    message_list_selector,
    services_request_list_selector,
)
from api.v1.user.market_place.services import (
    create_services_conversation,
    create_service_message,
    create_services_request,
    decide_service_request,
    create_schedule_proposal,
    decide_schedule_proposal,
    confirm_completion,
    create_service_review,
    create_business_referral,
    create_local_business_services,
    update_local_business_services,
    delete_local_business_services,
    create_neighborhood_to_neighborhood_services,
)

router = Router(tags=["market_place"])


@router.get(
    "/category",
    response={200: List[LocalServiceCategorySchema]},
    summary="نمایش دسته بندی ها",
)
def show_categories(request):
    res = category_selector()
    return Status(200, res)


@router.get(
    "/category/{category_id}",
    response={200: LocalServiceCategorySchema},
    summary="نمایش دسته بندی ها",
)
def show_dtail_categories(request, category_id: int):
    res = category_detail_selector(category_id=category_id)
    return Status(200, res)


@router.get(
    "/local_business",
    response={200: List[LocalBusinessSchema]},
    summary="کسب و کار های محلی",
)
@paginate(PageNumberPagination, page_size=20)
def show_local_business(request, neighborhood_id: int):
    res = local_business_selector(neighborhood_id=neighborhood_id)
    return Status(200, res)


@router.patch(
    "/local_business/{local_business_id}/update",
    response={200: LocalBusinessSchema},
    summary="اپدیت اطلاعت بزینس",
)
def update_local_business(
    request, local_business_id: int, data: LocalBusinessUpdateSchema
):
    user_id = extract_user_id(request)
    res = update_local_business_services(
        user_id=user_id, local_business_id=local_business_id, data=data
    )
    return Status(200, res)


@router.delete(
    "/local_business/{local_business_id}/delete",
    response={204: None},
    summary="حذف بیزینس",
)
def delete_local_business(request, local_business_id: int):
    user_id = extract_user_id(request)
    res = delete_local_business_services(
        user_id=user_id, local_business_id=local_business_id
    )
    return Status(204, res)


@router.post(
    "/local_business", response={201: LocalBusinessSchema}, summary="ایجاد کسب و کار"
)
def create_local_business(request, data: LocalBusinessCreateSchema):
    user_id = extract_user_id(request)
    res = create_local_business_services(user_id=user_id, data=data)
    return Status(201, res)


@router.get(
    "/local_business/{local_business_id}",
    response={200: LocalBusinessSchema},
    summary="کسب و کار های محلی",
)
def show_detail_local_business(request, neighborhood_id: int, local_business_id: int):
    res = local_business_detail_selector(
        neighborhood_id=neighborhood_id, local_business_id=local_business_id
    )
    return Status(200, res)


@router.get(
    "/local_business/{local_business_id}/items",
    response={200: List[BusinessPortfolioItemSchema]},
    summary="ایتم کسب و کار های محلی",
)
@paginate(PageNumberPagination, page_size=20)
def business_portfolio_items(request, local_business_id: int):
    res = local_business_list_selector(local_business_id=local_business_id)
    return Status(200, res)


@router.get(
    "/local_business/{local_business_id}/items/{item_id}",
    response={200: BusinessPortfolioItemSchema},
    summary="ایتم کسب و کار های محلی",
)
def detail_business_portfolio_items(request, local_business_id: int, item_id: int):
    res = detail_local_business_selector(
        local_business_id=local_business_id, item_id=item_id
    )
    return Status(200, res)


@router.post(
    "/local_business/{local_business_id}/conversations",
    response={201: ServiceConversationSchema},
    summary="ایجاد مکالمه بر روی کسب و کار",
)
def create_business_conversation(request, local_business_id: int):
    user_id = extract_user_id(request)
    res = create_services_conversation(user_id=user_id, business_id=local_business_id)
    return Status(201, res)


@router.get(
    "/local_business/{local_business_id}/conversations",
    response={200: List[ServiceConversationSchema]},
    summary="نمایش مکالمه های بر روی کسب و کار",
)
@paginate(PageNumberPagination, page_size=20)
def business_conversation_list(request, local_business_id: int):
    user_id = extract_user_id(request)
    res = business_conversation_list_selector(
        user_id=user_id, business_id=local_business_id
    )
    return Status(200, res)


@router.post(
    "/local_business/{local_business_id}/conversations/{conversation_id}/message",
    response={201: ServiceMessageSchema},
    summary="ایجاد پیام",
)
def create_message(
    request,
    conversation_id: int,
    local_business_id: int,
    data: ServiceMessageDataSchema,
):
    user_id = extract_user_id(request)
    res = create_service_message(
        user_id=user_id,
        conversation_id=conversation_id,
        data=data,
        business_id=local_business_id,
    )
    return Status(201, res)


@router.get(
    "/local_business/conversations/{conversation_id}/messages",
    response={200: List[ServiceMessageSchema]},
    summary="لیست پیام های یک مکالمه",
)
@paginate(PageNumberPagination, page_size=20)
def message_list(request, conversation_id: int):
    user_id = extract_user_id(request)
    res = message_list_selector(conversation_id=conversation_id, user_id=user_id)
    return Status(200, res)


@router.post(
    "/local_business/{local_business_id}/service_request",
    response={201: ServiceRequestSchema},
    summary="درخواست کار برای کسب و کار",
)
def services_request(request, local_business_id: int, data: ServiceRequestCreateSchema):
    user_id = extract_user_id(request)
    res = create_services_request(
        user_id=user_id, business_id=local_business_id, data=data
    )
    return Status(201, res)


@router.get(
    "/local_business/{local_business_id}/service_request",
    response={200: List[ServiceRequestSchema]},
    summary="نمایش درخواست کار برای کسب و کار",
)
@paginate(PageNumberPagination, page_size=20)
def services_list_request(request, local_business_id: int):
    user_id = extract_user_id(request)
    res = services_request_list_selector(user_id=user_id, business_id=local_business_id)
    return Status(200, res)


@router.post(
    "/service_request/{request_id}/accept", response={200: ServiceRequestSchema}
)
def accept_request(request, request_id: int):
    user_id = extract_user_id(request)
    res = decide_service_request(
        request_id=request_id, owner_user_id=user_id, accept=True
    )
    return Status(200, res)


@router.post(
    "/service_request/{request_id}/reject", response={200: ServiceRequestSchema}
)
def reject_request(request, request_id: int, data: ServiceRequestDecisionSchema):
    user_id = extract_user_id(request)
    return Status(
        200,
        decide_service_request(
            request_id=request_id,
            owner_user_id=user_id,
            accept=False,
            rejected_reason=data.rejected_reason,
        ),
    )


@router.post("/service_request/{request_id}/proposals", response={201: dict})
def add_proposal(request, request_id: int, data: ScheduleProposalCreateSchema):
    """kind --> (INITIAL, CHANGE)"""
    user_id = extract_user_id(request)
    proposal = create_schedule_proposal(
        request_id=request_id,
        user_id=user_id,
        kind=data.kind,
        starts_at=data.starts_at,
        ends_at=data.ends_at,
        detail=data.detail,
    )
    return Status(201, {"id": proposal.id, "status": proposal.status})


@router.post("/proposals/{proposal_id}/decide", response={200: dict})
def proposal_decide(request, proposal_id: int, data: ScheduleProposalDecisionSchema):
    user_id = extract_user_id(request)
    proposal = decide_schedule_proposal(
        proposal_id=proposal_id, user_id=user_id, accept=data.accept
    )
    return Status(200, {"id": proposal.id, "status": proposal.status})


@router.post(
    "/service_request/{request_id}/complete", response={200: ServiceRequestSchema}
)
def complete_request(request, request_id: int):
    user_id = extract_user_id(request)
    res = confirm_completion(request_id=request_id, user_id=user_id)
    return Status(200, res)


@router.post("/service_request/{request_id}/reviews", response={201: dict})
def add_review(request, request_id: int, data: ServiceReviewCreateSchema):
    """target --> (BUSINESS, RESIDENT)"""
    user_id = extract_user_id(request)
    review = create_service_review(
        request_id=request_id,
        user_id=user_id,
        target=data.target,
        rating=data.rating,
        comment=data.comment,
    )
    return Status(201, {"id": review.id, "rating": review.rating})


@router.post("/local_business/{local_business_id}/referrals", response={201: dict})
def add_referral(request, local_business_id: int, data: BusinessReferralCreateSchema):
    user_id = extract_user_id(request)
    referral = create_business_referral(
        business_id=local_business_id,
        referrer_user_id=user_id,
        referred_user_id=data.referred_user_id,
    )
    return Status(201, {"id": referral.id, "points_awarded": referral.points_awarded})


@router.post(
    "/neighbor_to_neighborhood",
    response={201: NeighborhoodNeighborSchema},
    summary="همسایه به همساه",
)
def create_neighborhood_to_neighborhood(
    request, data: NeighborhoodNeighborCreateSchema
):
    res = create_neighborhood_to_neighborhood_services(data=data)
    return Status(201, res)
