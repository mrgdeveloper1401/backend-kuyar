from typing import Optional
from django.db.models import Q, QuerySet
from ninja.errors import HttpError

from api.utils.exceptions import ValidationError, ObjectNotFound
from apps.building_app.models import (
    Building,
    BuildingMembership,
    BuildingUnit,
    ResidentRoleChoices,
    ResidentStatusChoices,
    RedFlag,
    Neighborhood,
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
        raise HttpError(404, "ساختمان یافت نشد")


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
        return Neighborhood.objects.get(id=neighborhood_id)
    except Neighborhood.DoesNotExist:
        raise ObjectNotFound(message="محله مورد نظر پیدا نشد")
