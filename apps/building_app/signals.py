# apps/building_app/signals.py
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.building_app.models import Building
from apps.building_app.tasks import verify_building_postal_code


@receiver(post_save, sender=Building)
def verify_building(sender, instance, created, **kwargs):
    if not created or not instance.postal_code:
        return

    building_id = instance.pk
    postal_code = instance.postal_code
    city_id = instance.city_id
    user_id = instance.creator_user_id

    transaction.on_commit(
        lambda: verify_building_postal_code.delay(
            building_id, postal_code, city_id, user_id
        )
    )
