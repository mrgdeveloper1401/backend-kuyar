from typing import Any, Dict, List, Optional

from django.db.backends.postgresql.psycopg_any import DateTimeTZRange
from django.utils import timezone
from ninja.errors import HttpError

from api.utils.exceptions import ObjectAlreadyExists, ValidationError, PermissionDenied
from apps.building_app.models import (
    Building,
    BuildingMembership,
    BuildingUnit,
    ResidentRoleChoices,
    ResidentStatusChoices,
    RedFlag,
    ParkingReservation,
)
from apps.building_app.tasks import verify_building_postal_code
from .schema import ParkingReservationCreateSchema
from .selectors import (
    get_building_by_id,
    is_building_manager,
    detail_owner_building_selector,
    check_ref_flag_exists,
    check_neighborhood_selector,
    check_unit_selector,
    check_parking_reservation_exists_selector,
    check_capacity_parking_reservation_services,
)


def create_building_service(
    *,
    user_id: int,
    name: str,
    city_id: int,
    neighborhood_id: int | None = None,
    address: str,
    postal_code: str,
    total_floors: int = 1,
    total_units: int = 1,
    rules_text: str | None = None,
    latitude: str | None = None,
    longitude: str | None = None,
) -> Building:
    """ایجاد ساختمان و ثبت سازنده به عنوان مدیر تاییدشده."""
    if Building.objects.filter(postal_code=postal_code).exists():
        raise ObjectAlreadyExists("کد پستی ساختمان تکراری هست")

    # check neighborhood
    # neighborhood = check_neighborhood_selector(neighborhood_id=neighborhood_id)

    building = Building.objects.create(
        creator_user_id=user_id,
        name=name,
        city_id=city_id,
        # neighborhood_id=neighborhood.id,
        address=address,
        postal_code=postal_code,
        latitude=latitude,
        longitude=longitude,
        total_floors=total_floors,
        total_units=total_units,
        rules_text=rules_text,
    )

    return building


def update_building_service(
    *,
    building_id: int,
    user_id: int,
    data: Dict[str, Any],
) -> Building:
    """ویرایش اطلاعات ساختمان توسط ایجاد کننده ساختان."""
    building = detail_owner_building_selector(user_id=user_id, building_id=building_id)

    # check neighborhood_id
    # neighborhood_id = data.get("neighborhood_id", None)
    # if neighborhood_id:
    #     check_neighborhood_selector(neighborhood_id=data.get("neighborhood_id"))

    # check postal code
    if (
        building.is_accept
        and "postal_code" in data
        and building.postal_code != data["postal_code"]
    ):
        raise PermissionDenied("ساختمان تایید شده و کد پستی قابل ویرایش نیست")

    # check city
    if building.is_accept and "city" in data and building.city_id != data["city"]:
        raise PermissionDenied("ساختمان تایید شده و شهر قابل ویرایش نیست")

    for field, value in data.items():
        setattr(building, field, value)

    building.save()
    return building


def delete_building_service(*, user_id: int, building_id: int):
    """delete building"""
    building = detail_owner_building_selector(user_id=user_id, building_id=building_id)
    building.is_active = False
    building.save(update_fields=("is_active", "updated_at"))


def bulk_create_units_service(
    *,
    building_id: int,
    user_id: int,
    units_data: List[Dict[str, Any]],
) -> List[BuildingUnit]:
    """ایجاد دسته‌جمعی واحدهای ساختمان."""
    building = get_building_by_id(building_id=building_id)

    if not is_building_manager(building=building, user_id=user_id):
        raise HttpError(403, "شما مجاز به ایجاد واحد در این ساختمان نیستید.")

    units_to_create = [
        BuildingUnit(
            building=building,
            unit_number=unit["unit_number"],
            floor=unit.get("floor", 1),
            area_sqm=unit.get("area_sqm"),
        )
        for unit in units_data
    ]

    return BuildingUnit.objects.bulk_create(units_to_create)


def request_join_building_service(
    *,
    building_id: int,
    user_id: int,
    unit_id: Optional[int] = None,
    role: str = ResidentRoleChoices.TENANT,
) -> BuildingMembership:
    """ثبت درخواست پیوستن به ساختمان."""

    # check building
    get_building_by_id(building_id=building_id)

    unit = None
    if unit_id:
        try:
            unit = BuildingUnit.objects.get(
                id=unit_id,
                building_id=building_id,
                is_active=True,
            )
        except BuildingUnit.DoesNotExist:
            raise HttpError(404, "واحد انتخاب‌شده یافت نشد.")

    existing_membership = BuildingMembership.objects.filter(
        building_id=building_id, user_id=user_id, is_active=True
    ).first()

    if existing_membership:
        if existing_membership.status == ResidentStatusChoices.APPROVED:
            raise HttpError(400, "شما در حال حاضر عضو تاییدشده این ساختمان هستید.")
        if existing_membership.status == ResidentStatusChoices.PENDING:
            raise HttpError(
                400, "درخواست عضویت شما قبلاً ثبت شده و در انتظار تایید است."
            )
        # if existing_membership.status in (
        #     ResidentStatusChoices.LEFT or ResidentStatusChoices.REJECTED
        # ):
        #     existing_membership.role = role
        #     existing_membership.status = ResidentStatusChoices.PENDING
        #     existing_membership.approved_by_user_id = None
        #     existing_membership.approved_at = None
        #     existing_membership.save()
        #     return existing_membership

    return BuildingMembership.objects.create(
        building_id=building_id,
        unit=unit,
        user_id=user_id,
        role=role,
        status=ResidentStatusChoices.PENDING,
    )


def review_join_request_service(
    *,
    building_id: int,
    membership_id: int,
    manager_user_id: int,
    new_status: str,
) -> BuildingMembership:
    """تایید یا رد درخواست عضویت توسط مدیر."""
    building = get_building_by_id(building_id=building_id)

    if not is_building_manager(building=building, user_id=manager_user_id):
        raise HttpError(403, "شما دسترسی مدیریت این ساختمان را ندارید.")

    try:
        membership = BuildingMembership.objects.get(
            id=membership_id,
            building=building,
            is_active=True,
        )
    except BuildingMembership.DoesNotExist:
        raise HttpError(404, "درخواست عضویت یافت نشد.")

    if membership.status != ResidentStatusChoices.PENDING:
        raise HttpError(400, "این درخواست قبلاً تعیین وضعیت شده است.")

    membership.status = new_status
    if new_status == ResidentStatusChoices.APPROVED:
        membership.approved_by_user_id = manager_user_id
        membership.approved_at = timezone.now()

    membership.save(update_fields=["approved_by_user_id", "approved_at", "updated_at"])
    return membership


def leave_building_service(*, building_id: int, user_id: int) -> None:
    """ترک یا لغو عضویت ساختمان توسط کاربر."""
    try:
        membership = BuildingMembership.objects.get(
            building_id=building_id,
            user_id=user_id,
            status=ResidentStatusChoices.APPROVED,
            is_active=True,
        )
    except BuildingMembership.DoesNotExist:
        raise HttpError(404, "عضویت فعال در این ساختمان یافت نشد.")

    membership.status = ResidentStatusChoices.LEFT
    membership.save(update_fields=["updated_at", "status"])


def create_red_flag(
    *,
    building_id: int,
    reporter_user_id: int,
    reason: str,
    severity: int,
    description: str | None = None,
) -> RedFlag:
    # check building
    building = get_building_by_id(building_id=building_id)

    # check duplicated record
    check_ref_flag_exists(building_id=building_id, user_id=reporter_user_id)

    red_flag, created = RedFlag.objects.get_or_create(
        building_id=building.id,
        reporter_user_id=reporter_user_id,
        reason=reason,
        defaults={
            "severity": severity,
            "description": description,
        },
    )

    if not created:
        raise ValueError("شما قبلاً با همین دلیل این مورد را گزارش کرده‌اید.")

    return red_flag


def create_parking_reservation_services(
    *, user_id: int, unit_id: int, data: ParkingReservationCreateSchema
):
    if data.ends_at <= data.starts_at:
        raise ValidationError("پایان باید بعد از شروع باشد.")

    check_unit = check_unit_selector(unit_id=unit_id)

    # Preventing re-booking
    check_parking_reservation_exists_selector(
        user_id=user_id, unit_id=unit_id, is_guest=data.is_guest
    )

    # Checking parking availability
    check_capacity_parking_reservation_services(unit_id=unit_id, is_guest=data.is_guest)

    return ParkingReservation.objects.create(
        reserver_user_id=user_id,
        unit_id=check_unit.id,
        period=DateTimeTZRange(data.starts_at, data.ends_at),
        note=data.note,
        is_guest=data.is_guest,
    )


def verify_building_services(*, building_id: int, user_id: int) -> dict[str, str]:
    building = get_building_by_id(building_id=building_id)

    # check is_accept building
    if building.is_accept:
        raise PermissionDenied("کدپستی ساختمان قبلا تایید شده هست")

    # check owner building
    if building.creator_user_id != user_id:
        raise PermissionDenied("شما مجوز این کار رو ندارید")

    verify_building_postal_code.delay(
        building_id=building_id,
        postal_code=building.postal_code,
        city_id=building.city_id,
        user_id=user_id,
    )

    return {"message": "ok"}
