from decimal import Decimal
from typing import Any, Dict, List, Optional
from django.db import transaction
from django.utils import timezone
from ninja.errors import HttpError

from apps.building_app.models import (
    Building,
    BuildingMembership,
    BuildingUnit,
    ResidentRoleChoices,
    ResidentStatusChoices,
)
from .selectors import get_building_by_id, is_building_manager


def create_building_service(
    *,
    user_id: int,
    name: str,
    city_id: int,
    neighborhood_id: int,
    address: str,
    postal_code: Optional[str] = None,
    latitude: Optional[Decimal] = None,
    longitude: Optional[Decimal] = None,
    total_floors: int = 1,
    total_units: int = 1,
    rules_text: Optional[str] = None,
) -> Building:
    """ایجاد ساختمان و ثبت سازنده به عنوان مدیر تاییدشده."""
    with transaction.atomic():
        building = Building.objects.create(
            creator_user_id=user_id,
            name=name,
            city_id=city_id,
            neighborhood_id=neighborhood_id,
            address=address,
            postal_code=postal_code,
            latitude=latitude,
            longitude=longitude,
            total_floors=total_floors,
            total_units=total_units,
            rules_text=rules_text,
        )

        BuildingMembership.objects.create(
            building=building,
            user_id=user_id,
            role=ResidentRoleChoices.MANAGER,
            status=ResidentStatusChoices.APPROVED,
            approved_by_user_id=user_id,
            approved_at=timezone.now(),
        )

    return building


def update_building_service(
    *,
    building_id: int,
    user_id: int,
    data: Dict[str, Any],
) -> Building:
    """ویرایش اطلاعات ساختمان توسط مدیر."""
    building = get_building_by_id(building_id=building_id)

    if not is_building_manager(building=building, user_id=user_id):
        raise HttpError(403, "تنها مدیر ساختمان مجاز به ویرایش اطلاعات است.")

    for field, value in data.items():
        setattr(building, field, value)

    building.save()
    return building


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
