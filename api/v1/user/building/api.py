# api/v1/user/building/api.py
from typing import List, Optional
from ninja import Query, Router, Status
from django.http import HttpRequest

from .schema import (
    BuildingCreateIn,
    BuildingDetailOut,
    BuildingListOut,
    BuildingMembershipOut,
    BuildingUnitOut,
    BuildingUpdateIn,
    BulkUnitCreateIn,
    JoinBuildingIn,
    MembershipStatusUpdateIn,
    MessageOut,
    UserBuildingMembershipOut,
)
from .selectors import (
    get_building_by_id,
    get_user_building_memberships,
    list_building_members_selector,
    list_building_units_selector,
    list_buildings_selector,
    list_join_requests_selector,
)
from .services import (
    bulk_create_units_service,
    create_building_service,
    leave_building_service,
    request_join_building_service,
    review_join_request_service,
    update_building_service,
)

building_router = Router(tags=["Building"])


def _extract_user_id(request) -> int | None:
    if hasattr(request, "user"):
        return request.user.id
    elif hasattr(request.auth, "id"):
        return request.auth.id
    else:
        return None


# =========================================================
# Building CRUD & Listing
# =========================================================


@building_router.post(
    "/", response={201: BuildingDetailOut}, summary="ایجاد ساختمان جدید"
)
def create_building(request, data: BuildingCreateIn):
    user_id = _extract_user_id(request)
    building = create_building_service(user_id=user_id, **data.dict())
    return Status(201, building)


@building_router.get(
    "/", response={200: List[BuildingListOut]}, summary="لیست و جستجوی ساختمان‌ها"
)
def list_buildings(
    request,
    city_id: Optional[int] = Query(None),
    neighborhood_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    buildings = list_buildings_selector(
        city_id=city_id,
        neighborhood_id=neighborhood_id,
        search=search,
        limit=limit,
        offset=offset,
    )
    return Status(200, buildings)


@building_router.get(
    "/my-buildings/",
    response={200: List[UserBuildingMembershipOut]},
    summary="ساختمان‌های من",
)
def get_my_buildings(request):
    user_id = _extract_user_id(request)
    memberships = get_user_building_memberships(user_id=user_id)

    result = [
        UserBuildingMembershipOut(
            membership_id=m.id,
            role=m.role,
            status=m.status,
            building=BuildingListOut(
                id=m.building.id,
                name=m.building.name,
                city_id=m.building.city_id,
                neighborhood_id=m.building.neighborhood_id,
                address=m.building.address,
                total_units=m.building.total_units,
                created_at=m.building.created_at,
            ),
            unit_number=m.unit.unit_number if m.unit else None,
        )
        for m in memberships
    ]
    return Status(200, result)


@building_router.get(
    "/{building_id}/", response={200: BuildingDetailOut}, summary="جزئیات ساختمان"
)
def get_building(request, building_id: int):
    building = get_building_by_id(building_id=building_id)
    return Status(200, building)


@building_router.patch(
    "/{building_id}/",
    response={200: BuildingDetailOut},
    summary="ویرایش ساختمان (فقط مدیر)",
)
def update_building(request, building_id: int, data: BuildingUpdateIn):
    user_id = _extract_user_id(request)
    updated_building = update_building_service(
        building_id=building_id,
        user_id=user_id,
        data=data.dict(exclude_unset=True),
    )
    return Status(200, updated_building)


# =========================================================
# Units Management
# =========================================================


@building_router.post(
    "/{building_id}/units/",
    response={201: List[BuildingUnitOut]},
    summary="افزودن دسته‌جمعی واحدها (فقط مدیر)",
)
def create_units(request, building_id: int, data: BulkUnitCreateIn):
    user_id = _extract_user_id(request)
    created_units = bulk_create_units_service(
        building_id=building_id,
        user_id=user_id,
        units_data=[u.dict() for u in data.units],
    )
    return Status(201, created_units)


@building_router.get(
    "/{building_id}/units/",
    response={200: List[BuildingUnitOut]},
    summary="لیست واحدهای ساختمان",
)
def list_building_units(request, building_id: int):
    units = list_building_units_selector(building_id=building_id)
    return Status(200, units)


# =========================================================
# Memberships & Join Requests
# =========================================================


@building_router.post(
    "/{building_id}/join/",
    response={201: MessageOut},
    summary="درخواست عضویت در ساختمان",
)
def request_join_building(request, building_id: int, data: JoinBuildingIn):
    user_id = _extract_user_id(request)
    request_join_building_service(
        building_id=building_id,
        user_id=user_id,
        unit_id=data.unit_id,
        role=data.role,
    )
    return Status(
        201, {"message": "درخواست عضویت با موفقیت ثبت شد و در انتظار تایید مدیر است."}
    )


@building_router.get(
    "/{building_id}/members/",
    response={200: List[BuildingMembershipOut]},
    summary="لیست ساکنین تاییدشده",
)
def list_building_members(request, building_id: int):
    memberships = list_building_members_selector(building_id=building_id)
    result = [
        BuildingMembershipOut(
            id=m.id,
            building_id=m.building_id,
            unit_id=m.unit_id,
            unit_number=m.unit.unit_number if m.unit else None,
            user_id=m.user_id,
            role=m.role,
            status=m.status,
            approved_by_user_id=m.approved_by_user_id,
            approved_at=m.approved_at,
            created_at=m.created_at,
        )
        for m in memberships
    ]
    return Status(200, result)


@building_router.get(
    "/{building_id}/join-requests/",
    response={200: List[BuildingMembershipOut]},
    summary="لیست درخواست‌های عضویت (فقط مدیر)",
)
def list_join_requests(request, building_id: int):
    user_id = _extract_user_id(request)
    memberships = list_join_requests_selector(building_id=building_id, user_id=user_id)
    result = [
        BuildingMembershipOut(
            id=m.id,
            building_id=m.building_id,
            unit_id=m.unit_id,
            unit_number=m.unit.unit_number if m.unit else None,
            user_id=m.user_id,
            role=m.role,
            status=m.status,
            approved_by_user_id=m.approved_by_user_id,
            approved_at=m.approved_at,
            created_at=m.created_at,
        )
        for m in memberships
    ]
    return Status(200, result)


@building_router.patch(
    "/{building_id}/join-requests/{membership_id}/",
    response={200: MessageOut},
    summary="تعیین وضعیت درخواست عضویت (فقط مدیر)",
)
def review_join_request(
    request, building_id: int, membership_id: int, data: MembershipStatusUpdateIn
):
    user_id = _extract_user_id(request)
    membership = review_join_request_service(
        building_id=building_id,
        membership_id=membership_id,
        manager_user_id=user_id,
        new_status=data.status,
    )
    return Status(
        200,
        {
            "message": f"وضعیت عضویت با موفقیت به {membership.get_status_display()} تغییر یافت."
        },
    )


@building_router.post(
    "/{building_id}/leave/",
    response={200: MessageOut},
    summary="خروج / لغو عضویت در ساختمان",
)
def leave_building(request, building_id: int):
    user_id = _extract_user_id(request)
    leave_building_service(building_id=building_id, user_id=user_id)
    return Status(200, {"message": "شما با موفقیت از این ساختمان خارج شدید."})
