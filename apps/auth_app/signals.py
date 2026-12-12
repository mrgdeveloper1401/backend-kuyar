from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch.dispatcher import receiver

from apps.auth_app.models import UserVerify, User


@receiver(post_save, sender=UserVerify)
def create_verify_user(sender, instance, created, **kwargs):
    def _update_is_verified_user():
        return User.objects.filter(id=instance.user_id).update(is_verified=True)

    def _cancel_verify_user():
        return User.objects.filter(id=instance.user_id).update(is_verified=False)

    if instance.is_verify_phone_and_nation_code:
        transaction.on_commit(_update_is_verified_user)

    if not instance.is_verify_phone_and_nation_code:
        transaction.on_commit(_cancel_verify_user)


@receiver(post_save, sender=User)
def clear_user_cache(sender, instance, **kwargs):
    def _clear_user_cache():
        cache.delete(f"user_me_{instance.id}")

    transaction.on_commit(_clear_user_cache)
