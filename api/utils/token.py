# api/utils/token.py
from django.utils import timezone
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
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


def generate_access_token_by_refresh(refresh_token_str: str) -> dict[str, str]:
    try:
        refresh = RefreshToken(refresh_token_str)
        new_access_token = str(refresh.access_token)
        now = timezone.now()

        return {
            "access": new_access_token,
            "access_token_life_time": now + SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"],
        }
    except (TokenError, InvalidToken) as e:
        raise ValueError(f"توکن نامعتبر یا منقضی شده است: {str(e)}")
