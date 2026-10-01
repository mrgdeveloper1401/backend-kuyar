from typing import Optional
from django.db.models import Q, QuerySet
from django.shortcuts import get_object_or_404
from ninja.errors import HttpError

from api.utils.exceptions import (
    ValidationError,
    ObjectNotFound,
    ObjectAlreadyExists,
    PermissionDenied,
)
from apps.building_app.models import (
    Building,
    BuildingMembership,
    BuildingUnit,
    ResidentRoleChoices,
    ResidentStatusChoices,
    RedFlag,
    Neighborhood,
    BuildingParkingSetting,
    SupportTicket,
    ParkingReservation,
    SupportTicketMessage,
    UnitCharge,
)


def is_building_manager(*, building: Building, user_id: int) -> bool:
    """بررسی اینکه آیا کاربر مدیر یا سازنده ساختمان است."""
    if building.creator_user_id == user_id:
        return True
    return BuildingMembership.objects.filter(
        building=building,
        user_id=user_id,
        role=ResidentRoleChoices.MANAGER,
        status=ResidentStatusChoices.APPROVED,
        is_active=True,
    ).exists()


def get_building_by_id(*, building_id: int) -> Building:
    """واکشی ساختمان بر اساس شناسه."""
    try:
        return Building.objects.get(
            id=building_id,
            is_active=True,
        )
    except Building.DoesNotExist:
        raise HttpError(404, "ساختمان مورد نظر یافت نشد.")


def list_buildings_selector(
    *,
    city_id: Optional[int] = None,
    neighborhood_id: Optional[int] = None,
    search: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
) -> QuerySet[Building]:
    """واکشی و فیلتر لیست ساختمان‌ها."""
    queryset = Building.objects.filter(
        is_active=True,
    )

    if city_id:
        queryset = queryset.filter(city_id=city_id)
    if neighborhood_id:
        queryset = queryset.filter(neighborhood_id=neighborhood_id)
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) | Q(address__icontains=search)
        )

    return queryset.order_by("-id")[offset : offset + limit]


def get_user_building_memberships(*, user_id: int) -> QuerySet[BuildingMembership]:
    """لیست عضویت‌های کاربر در ساختمان‌ها."""
    fields = (
        "building__name",
        "building__city_id",
        "building__neighborhood_id",
        "building__address",
        "building__total_units",
        "building__created_at",
        "unit__unit_number",
        "role",
        "status",
    )
    return (
        BuildingMembership.objects.filter(
            user_id=user_id,
            is_active=True,
            building__is_active=True,
            unit__is_active=True,
        )
        .select_related("building", "unit")
        .order_by("-id")
        .only(*fields)
    )


def list_building_units_selector(*, building_id: int) -> QuerySet[BuildingUnit]:
    """لیست واحدهای یک ساختمان."""
    get_building_by_id(building_id=building_id)
    return BuildingUnit.objects.filter(
        building_id=building_id,
        is_active=True,
    )


def check_unit_selector(*, unit_id: int):
    try:
        return get_object_or_404(BuildingUnit, id=unit_id)
    except BuildingUnit.DoesNotExist:
        raise ObjectNotFound("unit dose not exists")


def list_owner_building_selector(*, user_id: int) -> QuerySet[Building]:
    """لیست ساختمان های ایجاد شده توسط کاربر"""
    return (
        Building.objects.filter(creator_user_id=user_id, is_active=True)
        .defer("is_deleted", "deleted_at")
        .order_by("-id")
    )


def detail_owner_building_selector(*, user_id: int, building_id: int) -> Building:
    """واکشی ساختمان ایجاد شده توسط کاربر"""
    try:
        return Building.objects.get(
            creator_user_id=user_id, is_active=True, id=building_id
        )
    except Building.DoesNotExist:
        raise ObjectNotFound("ساختمان یافت نشد")


def check_ref_flag_exists(*, building_id: int, user_id: int) -> bool:
    """چک کردن درخواست از قبل وجود دارد"""
    if RedFlag.objects.filter(
        building_id=building_id, reporter_user_id=user_id
    ).exists():
        raise ValidationError(message="شما از قبل درخواست رو ارسال کردید")
    return False


def get_user_red_flags(*, user_id) -> RedFlag:
    """لیست درخواست های کاربر"""
    return RedFlag.objects.filter(
        reporter_user_id=user_id,
    ).order_by("-id")


def user_is_building_member(user_id: int, building_id: int) -> bool:
    """آیا کاربر عضو تاییدشده‌ی این ساختمان است؟"""
    return BuildingMembership.objects.filter(
        user_id=user_id,
        building_id=building_id,
        status=ResidentStatusChoices.APPROVED,
        is_active=True,
    ).exists()


def user_is_neighborhood_member(user_id: int, neighborhood_id: int) -> bool:
    """
    آیا کاربر ساکن یکی از ساختمان‌های این محله است؟
    """
    building_ids = Building.objects.filter(
        neighborhood_id=neighborhood_id,
        is_active=True,
    ).values_list("id", flat=True)

    return BuildingMembership.objects.filter(
        user_id=user_id,
        building_id__in=building_ids,
        status=ResidentStatusChoices.APPROVED,
        is_active=True,
    ).exists()


def check_neighborhood_selector(neighborhood_id: int) -> Neighborhood:
    try:
        return Neighborhood.objects.get(id=neighborhood_id, is_active=True)
    except Neighborhood.DoesNotExist:
        raise ObjectNotFound(message="محله مورد نظر پیدا نشد")


def show_parking_setting_selector(*, unit_id: int):
    """نمایش میزان ظرفیت پارکینگ های یک واحد"""
    # TODO, check unit
    try:
        get_obj = get_object_or_404(
            BuildingParkingSetting, unit_id=unit_id, is_active=True
        )
        return get_obj
    except BuildingParkingSetting.DoesNotExist:
        raise ObjectNotFound("parking dose not found")


def check_ticket_subject_selector(*, subject_id: int, unit_id: int):
    try:
        get_obj = get_object_or_404(
            SupportTicket, id=subject_id, is_active=True, unit_id=unit_id
        )
        return get_obj
    except SupportTicket.DoesNotExist:
        raise ObjectNotFound("subject ticket_id not found")


def check_parking_reservation_exists_selector(
    *, user_id: int, unit_id: int, is_guest: bool
):
    """چک کردن ایا کاربر از قبل پارینگی رو رزر رو کرده هست"""
    # if is guest
    if is_guest:
        ParkingReservation.objects.filter(
            reserver_user_id=user_id,
            unit_id=unit_id,
            status="CONFIRMED",
            is_guest=True,
            is_active=True,
        )

    if ParkingReservation.objects.filter(
        reserver_user_id=user_id, unit_id=unit_id, status="CONFIRMED", is_active=True
    ).exists():
        raise ObjectAlreadyExists()


def check_capacity_parking_reservation_services(*, unit_id: int, is_guest: bool):
    """چک کردن ظرفیت پارینگ موجود برای رزرو"""
    get_parking_setting = show_parking_setting_selector(unit_id=unit_id)

    parking_capacity = get_parking_setting.default_spots_per_unit
    is_guest_capacity = get_parking_setting.guest_spot_count

    if is_guest:
        if is_guest_capacity == 0:
            raise PermissionDenied(
                message="فضای خالی برای حالت مهمان در نظر گرفته نشده هست"
            )
        reservation_count = ParkingReservation.objects.filter(
            unit_id=unit_id, status="CONFIRMED", is_guest=True
        ).count()

        if is_guest_capacity == reservation_count:
            raise PermissionDenied(
                message="فضای خالی برای پارکینگ در حالت مهمان موجود نیست"
            )
    else:
        reservation_count = ParkingReservation.objects.filter(
            unit_id=unit_id, status="CONFIRMED"
        ).count()

        if parking_capacity == reservation_count:
            raise PermissionDenied(message="فضای خالی برای پارکینگ موجود نیست")


def parking_reservation_services(*, unit_id: int, user_id: int):
    """نمایش پارکینگ های رزور شده توسط کاربر"""
    return ParkingReservation.objects.filter(
        reserver_user_id=user_id, unit_id=unit_id, status="CONFIRMED"
    )


def subject_ticket_list_selector(*, unit_id: int, user_id: int):
    """نمایش لیست تیکت ها"""
    return SupportTicket.objects.filter(
        unit_id=unit_id, requester_user_id=user_id, is_active=True
    )


def message_ticket_list_selector(*, ticket_id: int):
    """نمایش پیام های تیکت"""
    return SupportTicketMessage.objects.filter(ticket_id=ticket_id)


def unit_charge_selector(*, unit_id: int):
    """نمایش قبض های هر واحد"""
    return UnitCharge.objects.filter(unit_id=unit_id)
