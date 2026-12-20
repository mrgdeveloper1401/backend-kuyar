# apps/building_app/tasks.py
import logging

from celery import shared_task

from api.v1.user.auth.seclectors import verify_postal_code
from apps.building_app.models import Building
from apps.core_app.models import City
from apps.notification_app.models import UserNotification

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=2,
    queue="celery",
)
def verify_building_postal_code(
    self, building_id: int, postal_code: str, city_id: int, user_id: int
):
    res = verify_postal_code(postal_code=postal_code)

    if res.get("result") != 1:
        logger.info(
            "postal inquiry failed for building %s: %s",
            building_id,
            res.get("response_body", {}).get("message"),
        )
        return

    city = City.objects.filter(pk=city_id).only("id", "name").first()
    if city is None:
        logger.error("city %s not found for building %s", city_id, building_id)
        return

    address = res["response_body"]["data"].get("address") or {}
    inquiry_city = (address.get("city") or "").strip()
    if inquiry_city != city.name.strip():
        logger.info(
            "city mismatch for building %s: inquiry=%s db=%s",
            building_id,
            inquiry_city,
            city.name,
        )
        return

    updated = Building.objects.filter(pk=building_id, is_accept=False).update(
        is_accept=True
    )
    if not updated:
        return

    UserNotification.objects.create(
        user_id=user_id,
        title="تایید ساختمان",
        content="ساختمان با موفقیت تایید شد",
    )
