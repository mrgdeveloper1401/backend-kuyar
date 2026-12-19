# api/v1/user/notification/api.py
from typing import List

from ninja import Router, Status
from ninja.pagination import paginate, PageNumberPagination

from .schemas import (
    NotificationMessageSchema,
    UnreadNotificationCountSchema,
    UserNotificationSchema,
)
from .selectors import (
    get_user_notifications_selector,
    get_unread_notifications_count_selector,
)
from .services import mark_all_notifications_as_read_service

notification_router = Router(tags=["Notifications"])


@notification_router.get(
    "/notifications",
    response=List[UserNotificationSchema],
)
@paginate(PageNumberPagination, page_size=20)
def get_user_notifications(
    request,
    only_unread: bool = False,
):
    user_id = request.auth.id

    notifications = get_user_notifications_selector(
        user_id=user_id,
        only_unread=only_unread,
    )

    return Status(200, notifications)


@notification_router.get(
    "/notifications/unread-count",
    response=UnreadNotificationCountSchema,
)
def get_unread_notifications_count(request):
    user_id = request.auth.id

    count = get_unread_notifications_count_selector(
        user_id=user_id,
    )

    return Status(
        200,
        {
            "count": count,
        },
    )


@notification_router.patch(
    "/notifications/read-all",
    response=NotificationMessageSchema,
)
def mark_all_notifications_as_read(request):
    user_id = request.auth.id

    updated_count = mark_all_notifications_as_read_service(
        user_id=user_id,
    )

    return Status(
        200,
        {
            "message": f"{updated_count} اعلان به‌عنوان خوانده‌شده علامت‌گذاری شد.",
        },
    )
