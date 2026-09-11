# api/v1/user/auth

from api.v1.user.auth.exceptions import ObjectNotFound
from apps.auth_app.models import UserVerify


def user_verify_selector(*, user_id: int) -> UserVerify:
    try:
        return UserVerify.objects.get(user_id=user_id)
    except UserVerify.DoesNotExist:
        raise ObjectNotFound()
