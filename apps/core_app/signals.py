from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch.dispatcher import receiver
from django.core.cache import cache

from apps.core_app.models import State, City


@receiver(post_save, sender=State)
def clear_cache_state(sender, instance, **kwargs):
    transaction.on_commit(
        lambda : cache.delete("state_list")
    )

@receiver(post_save, sender=City)
def clear_cache_city(sender, instance, **kwargs):
    transaction.on_commit(
        lambda : cache.delete(f"city_list_state_id:{instance.state_id}")
    )
