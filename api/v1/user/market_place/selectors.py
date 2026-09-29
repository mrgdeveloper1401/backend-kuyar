from django.db.models import Q
from django.shortcuts import get_object_or_404

from api.utils.exceptions import ObjectNotFound
from apps.marketplace_app.models import (
    LocalServiceCategory,
    LocalBusiness,
    BusinessPortfolioItem,
    ServiceConversation,
    ServiceMessage,
    NeighborhoodNeighbor,
    ServiceRequest,
)


def category_selector():
    """نمایش دسته بندی ها"""
    return LocalServiceCategory.objects.filter(is_active=True)


def category_detail_selector(category_id: int):
    """نمایش جزئیات دسته بندی"""
    try:
        return get_object_or_404(LocalServiceCategory, id=category_id, is_active=True)
    except LocalServiceCategory.DoesNotExist:
        raise ObjectNotFound(message="دسته بندی یافت نشد")


def local_business_selector(neighborhood_id: int):
    neighbor_ids = NeighborhoodNeighbor.objects.filter(
        neighborhood_id=neighborhood_id
    ).values_list("neighbor_neighborhood_id", flat=True)

    return (
        LocalBusiness.objects.filter(is_active=True, status="ACTIVE")
        .filter(
            Q(neighborhood_id=neighborhood_id)
            | Q(neighborhood_id__in=neighbor_ids, discoverable_in_neighbors=True)
        )
        .order_by("-id")
    )


def local_business_detail_selector(neighborhood_id: int, local_business_id: int):
    """نمایش جزيیات کسب و کار"""
    try:
        return get_object_or_404(
            LocalBusiness,
            neighborhood_id=neighborhood_id,
            is_active=True,
            status="ACTIVE",
            id=local_business_id,
        )
    except LocalBusiness.DoesNotExist:
        raise ObjectNotFound()


def local_business_list_selector(local_business_id: int):
    """نمایش ایتم ها یا پست های هر بیزینس"""
    return BusinessPortfolioItem.objects.filter(
        business_id=local_business_id, is_active=True
    ).order_by("-id")


def detail_local_business_selector(local_business_id: int, item_id: int):
    """جزيیات ایتم ها یا پست های هر بیزینس"""
    try:
        return get_object_or_404(
            BusinessPortfolioItem,
            business_id=local_business_id,
            id=item_id,
            is_active=True,
        )
    except LocalBusiness.DoesNotExist:
        raise ObjectNotFound()


def business_conversation_list_selector(business_id: int, user_id: int):
    """نمایش مکالمه های کاربر بر روی بیزینس"""
    return ServiceConversation.objects.filter(
        business_id=business_id,
        resident_user_id=user_id,
        is_active=True,
    ).order_by("-id")


def message_list_selector(conversation_id: int, user_id: int):
    """نمیایش لیست پیام های یک مکالمه"""
    return ServiceMessage.objects.filter(
        conversation_id=conversation_id,
        is_active=True,
    )


def services_request_list_selector(business_id: int, user_id: int):
    """نمایش درخواست های ارسال شده به کسب و کار"""
    return ServiceRequest.objects.filter(
        business_id=business_id, requester_user_id=user_id
    )


def check_business(business_id: int):
    """چک کردن این که کسب و کار وجود دارد یا خیر"""
    try:
        return get_object_or_404(LocalBusiness, id=business_id, is_active=True)
    except LocalBusiness.DoesNotExist:
        raise ObjectNotFound(message="بیزینس وجود ندارد")


def check_conversation_selector(conversation_id: int, user_id: int, business_id: int):
    """چک کردن مکالمه"""
    try:
        return get_object_or_404(
            ServiceConversation,
            is_active=True,
            id=conversation_id,
            business_id=business_id,
            resident_user_id=user_id,
        )
    except ServiceConversation.DoesNotExist:
        raise ObjectNotFound()


def check_request_id(request_id: int):
    try:
        return get_object_or_404(ServiceRequest, id=request_id, is_active=True)
    except ServiceRequest.DoesNotExist:
        raise ObjectNotFound(message="درخواست یافت نشد")
