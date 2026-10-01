# api/v1/user/building/api.py
from typing import List
from ninja import Router, Status
from ninja.pagination import paginate, PageNumberPagination

from api.utils.exceptions import ValidationError
from .schema import (
    BuildingCreateIn,
    BuildingDetailOut,
    BuildingListOut,
    BuildingUnitOut,
    BuildingUpdateIn,
    JoinBuildingIn,
    MessageOut,
    UserBuildingMembershipOut,
    RedFlagListSchema,
    RedFlagCreateSchema,
    BuildingParkingSettingSchema,
    SupportTicketCreateSchema,
    SupportTicketOutSchema,
    SupportTicketMessageOutSchema,
    SupportTicketMessageCreateSchema,
    ParkingReservationOutSchema,
    ParkingReservationCreateSchema,
    UnitChargeSchema,
)
from .selectors import (
    get_building_by_id,
    get_user_building_memberships,
    list_building_units_selector,
    list_owner_building_selector,
    detail_owner_building_selector,
    get_user_red_flags,
    show_parking_setting_selector,
    parking_reservation_services,
    subject_ticket_list_selector,
    message_ticket_list_selector,
    unit_charge_selector,
)
from .services import (
    create_building_service,
    leave_building_service,
    request_join_building_service,
    update_building_service,
    delete_building_service,
    create_red_flag,
    create_ticket_subject_services,
    create_ticket_message_services,
    create_parking_reservation_services,
)
from ..auth.api import extract_user_id

building_router = Router(tags=["Building"])


@building_router.post(
    "/create", response={201: BuildingDetailOut}, summary="ایجاد ساختمان جدید"
)
def create_building(request, data: BuildingCreateIn):
    user_id = extract_user_id(request)
    building = create_building_service(user_id=user_id, **data.dict())
    return Status(201, building)


@building_router.get(
    "/owner-create/",
    response={200: list[BuildingDetailOut]},
    summary="لیست ساختمان های که توسط کاربر ایجاد شده است",
)
def owner_create(request):
    user_id = extract_user_id(request)
    result = list_owner_building_selector(user_id=user_id)
    return Status(200, result)


@building_router.get(
    "/owner-create-building/{id}/",
    response={200: BuildingDetailOut},
    summary="جزییات ساختمان های که توسط کاربر ایجاد شده است",
)
def detail_owner_create(request, id: int):
    user_id = extract_user_id(request)
    result = detail_owner_building_selector(user_id=user_id, building_id=id)
    return Status(200, result)


@building_router.patch(
    "/owner-create-building/{id}/",
    response={200: BuildingDetailOut},
    summary="اپدیت ساختمان های که توسط کاربر ایجاد شده است",
)
def detail_owner_create_update(request, id: int, data: BuildingUpdateIn):
    user_id = extract_user_id(request)
    result = update_building_service(
        user_id=user_id, building_id=id, data=data.dict(exclude_unset=True)
    )
    return Status(200, result)


@building_router.delete(
    "/owner-create_building/{id}",
    response={204: None},
    summary="حذف ساختمان توسط کاربر که ایجاد شده هست",
)
def detail_owner_create_delete(request, id: int):
    user_id = extract_user_id(request)
    delete_building_service(user_id=user_id, building_id=id)
    return Status(204, {})


@building_router.get(
    "/my-buildings/",
    response={200: List[UserBuildingMembershipOut]},
    summary="واکشی ساختمان بر اساس شناسه",
    description="دریافت ساختمان هایی که کاربر در ان ها عضو هستند",
)
def get_my_buildings(request):
    user_id = extract_user_id(request)
    memberships = get_user_building_memberships(user_id=user_id)

    # TODO, move result into selector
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
    "/{building_id}/",
    response={200: BuildingDetailOut},
    summary="جزئیات ساختمان",
    description="دریافت جزییات هر ساختمان",
)
def get_building(request, building_id: int):
    building = get_building_by_id(building_id=building_id)
    return Status(200, building)


@building_router.get(
    "/{building_id}/units/",
    response={200: List[BuildingUnitOut]},
    summary="لیست واحدهای ساختمان",
)
def list_building_units(request, building_id: int):
    units = list_building_units_selector(building_id=building_id)
    return Status(200, units)


@building_router.get(
    "/units/{unit_id}/receipt",
    response={200: List[UnitChargeSchema]},
    summary="نمایش قبض های واحد",
)
@paginate(PageNumberPagination, page_size=20)
def unit_receipt(request, unit_id: int):
    res = unit_charge_selector(unit_id=unit_id)
    return Status(200, res)


@building_router.post(
    "/{building_id}/join/",
    response={201: MessageOut},
    summary="درخواست عضویت در ساختمان",
)
def request_join_building(request, building_id: int, data: JoinBuildingIn):
    user_id = extract_user_id(request)
    request_join_building_service(
        building_id=building_id,
        user_id=user_id,
        unit_id=data.unit_id,
        role=data.role,
    )
    return Status(
        201, {"message": "درخواست عضویت با موفقیت ثبت شد و در انتظار تایید مدیر است."}
    )


@building_router.post(
    "/{building_id}/leave/",
    response={200: MessageOut},
    summary="خروج / لغو عضویت در ساختمان",
)
def leave_building(request, building_id: int):
    user_id = extract_user_id(request)
    leave_building_service(building_id=building_id, user_id=user_id)
    return Status(200, {"message": "شما با موفقیت از این ساختمان خارج شدید."})


@building_router.post(
    "/b/red/flag/",
    response={201: RedFlagListSchema},
    summary="ارسال گزارش تخلف",
)
def red_flag_api(
    request,
    payload: RedFlagCreateSchema,
):
    user_id = extract_user_id(request=request)
    # TODO, move into services
    try:
        red_flag = create_red_flag(
            reporter_user_id=user_id,
            building_id=payload.building_id,
            reason=payload.reason,
            severity=payload.severity,
            description=payload.description,
        )

    except ValueError as exc:
        raise ValidationError(message=str(exc))

    return Status(201, red_flag)


@building_router.get(
    "/b/red/flag/",
    response=list[RedFlagListSchema],
    summary="نمایش گزارش‌های ارسال‌شده توسط کاربر",
)
def list_my_red_flags(request):
    user_id = request.auth.id

    red_flags = get_user_red_flags(user_id=user_id)

    return Status(200, red_flags)


@building_router.get(
    "/{unit_id}/parking/show",
    response={200: BuildingParkingSettingSchema},
    summary="نمایش پاریکینگ های هر واحد",
)
def show_parking_settings(request, unit_id: int):
    res = show_parking_setting_selector(unit_id=unit_id)
    return Status(200, res)


@building_router.post(
    "/{unit_id}/parking/reservation/",
    response={201: ParkingReservationOutSchema},
    summary="ایجاد رزرو برای پارکینگ",
)
def create_parking_reservation(
    request, unit_id: int, data: ParkingReservationCreateSchema
):
    user_id = extract_user_id(request=request)
    res = create_parking_reservation_services(
        user_id=user_id, unit_id=unit_id, data=data
    )
    return Status(201, res)


@building_router.get(
    "/{unit_id}/parking/reservation/show",
    response={200: List[ParkingReservationOutSchema]},
    summary="نمایش پارکینگ های رزرو شده",
)
def show_reservation_parking(request, unit_id: int):
    user_id = extract_user_id(request=request)
    res = parking_reservation_services(user_id=user_id, unit_id=unit_id)
    return Status(200, res)


@building_router.post(
    "/{unit_id}/parking/create_subject_ticket/",
    response={201: SupportTicketOutSchema},
    summary="ایجاد موضوع تیکت",
)
def create_subject_ticket(request, unit_id: int, data: SupportTicketCreateSchema):
    """
    category --> "PARKING_QUOTA", _("اعتراض به تعداد پارکینگ"), "PARKING_RESERVATION", _("اعتراض به رزرو")
     "PARKING_ISSUE", _("مشکل جایگاه پارک"), "OTHER", _("سایر")
    """
    user_id = extract_user_id(request=request)
    res = create_ticket_subject_services(user_id=user_id, unit_id=unit_id, data=data)
    return Status(201, res)


@building_router.get(
    "/{unit_id}/parking/show_subject_ticket/",
    response={200: List[SupportTicketOutSchema]},
    summary="نمایش تیکت های کاربر",
)
@paginate(PageNumberPagination, page_size=20)
def show_subject_ticket(request, unit_id: int):
    user_id = extract_user_id(request=request)
    res = subject_ticket_list_selector(unit_id=unit_id, user_id=user_id)
    return Status(200, res)


@building_router.post(
    "/{unit_id}/parking/create_subject_ticket/{subject_id}/message",
    response={201: SupportTicketMessageOutSchema},
    summary="ایجاد تیکت",
)
def create_ticket(
    request, unit_id: int, subject_id: int, data: SupportTicketMessageCreateSchema
):
    user_id = extract_user_id(request=request)
    res = create_ticket_message_services(
        user_id=user_id, unit_id=unit_id, subject_id=subject_id, data=data
    )
    return Status(201, res)


@building_router.get(
    "/parking/create_subject_ticket/{subject_id}/message/",
    response={200: List[SupportTicketMessageOutSchema]},
    summary="نمایش پیام های تیکت",
)
@paginate(PageNumberPagination, page_size=20)
def message_ticket(request, subject_id: int):
    user_id = extract_user_id(request=request)
    res = message_ticket_list_selector(ticket_id=subject_id)
    return Status(200, res)
