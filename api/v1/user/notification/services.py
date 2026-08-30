# api/v1/user/notification/services.py

from django.db import transaction
from ninja.errors import HttpError

from apps.notification_app.models import UserNotification


def get_user_notifications_service(
    *,
    user_id: int,
    only_unread: bool = False,
):
    notifications = UserNotification.objects.filter(user_id=user_id, is_active=True)

    if only_unread:
        notifications = notifications.filter(is_read=False)

    return notifications.order_by("-id")


def get_unread_notifications_count_service(
    *,
    user_id: int,
) -> int:
    return UserNotification.objects.filter(
        user_id=user_id,
        is_active=True,
        is_read=False,
    ).count()


def mark_notification_as_read_service(
    *,
    user_id: int,
    notification_id: int,
) -> UserNotification:
    notification = UserNotification.objects.filter(
        id=notification_id,
        user_id=user_id,
        is_active=True,
        is_deleted=False,
    ).first()

    if not notification:
        raise HttpError(404, "اعلان موردنظر یافت نشد.")

    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=["is_read", "updated_at"])

    return notification


@transaction.atomic
def mark_all_notifications_as_read_service(
    *,
    user_id: int,
) -> int:
    updated_count = UserNotification.objects.filter(
        user_id=user_id,
        is_active=True,
        is_deleted=False,
        is_read=False,
    ).update(is_read=True)

    return updated_count
