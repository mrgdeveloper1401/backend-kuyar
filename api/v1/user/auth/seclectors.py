# api/v1/user/auth
import jwt

from api.utils.exceptions import AuthenticationFailed
from api.utils.exceptions import ObjectNotFound
from apps.auth_app.models import UserVerify
from base import settings


def user_verify_selector(*, user_id: int) -> UserVerify:
    try:
        return UserVerify.objects.get(user_id=user_id)
    except UserVerify.DoesNotExist:
        raise ObjectNotFound()


def user_token_verify_selector(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed("Invalid has expired")
    except jwt.InvalidTokenError:
        raise AuthenticationFailed("Invalid token")
    except Exception as e:
        raise AuthenticationFailed(str(e))
    else:
        return payload
