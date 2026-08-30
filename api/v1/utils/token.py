# api/v1/utils/token.py
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from apps.auth_app.models import User
from base.settings import SIMPLE_JWT


def build_token_response(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    now = timezone.now()
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
        "access_token_life_time": now + SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"],
        "refresh_token_life_time": now + SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"],
        "user": {
            "phone": user.phone,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_staff": user.is_staff,
        },
    }
