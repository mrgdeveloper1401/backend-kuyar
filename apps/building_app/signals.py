from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch.dispatcher import receiver

from apps.building_app.models import BuildingParkingSetting, Building


# @receiver(post_save, sender=Building)
# def create_building_parking_setting(sender, created, instance, **kwargs):
#     if created:
#         transaction.on_commit(
#             lambda: BuildingParkingSetting.objects.create(building_id=instance.id)
#         )
