# api/v1/user/selectors.py
from apps.notification_app.models import UserNotification


def get_user_notifications_selector(
    *,
    user_id: int,
    only_unread: bool = False,
):
    notifications = UserNotification.objects.filter(user_id=user_id, is_active=True)

    if only_unread:
        notifications = notifications.filter(is_read=False)

    return notifications.order_by("-id")


def get_unread_notifications_count_selector(
    *,
    user_id: int,
) -> int:
    return UserNotification.objects.filter(
        user_id=user_id,
        is_active=True,
        is_read=False,
    ).count()
