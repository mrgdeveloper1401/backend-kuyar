from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch.dispatcher import receiver

from apps.auth_app.models import UserVerify, User


@receiver(post_save, sender=UserVerify)
def create_verify_user(sender, instance, created, **kwargs):
    def _update_is_verified_user(user_id):
        return User.objects.filter(id=user_id).update(is_verified=True)

    if created:
        transaction.on_commit(lambda : _update_is_verified_user)
