# api/v1/user/notification/services.pyr
from apps.notification_app.models import UserNotification


def mark_all_notifications_as_read_service(
    *,
    user_id: int,
) -> int:
    updated_count = UserNotification.objects.filter(
        user_id=user_id,
        is_active=True,
        is_read=False,
    ).update(is_read=True)

    return updated_count
