# api/utils/authentication.py
import jwt
from django.http import HttpRequest
from ninja.errors import HttpError
from ninja.security import HttpBearer

from apps.auth_app.models import User
from base import settings


class AuthBearer(HttpBearer):
    def authenticate(self, request: HttpRequest, token: str):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            user_id = payload.get("user_id")
            token_type = payload.get("token_type")

            if token_type == "refresh":
                raise HttpError(401, "you must be use access_token")
            if not user_id:
                raise HttpError(401, "Invalid token")

            # get user from database
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                raise HttpError(401, "Invalid token")

            # attach user to request
            request.user = user
            request.auth = token

            return user

        except jwt.ExpiredSignatureError:
            raise HttpError(401, "Invalid has expired")
        except jwt.InvalidTokenError:
            raise HttpError(401, "Invalid token")
        except Exception as e:
            raise HttpError(401, str(e))
