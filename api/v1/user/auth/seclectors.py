# api/v1/user/auth
import jwt
import requests
from decouple import config

from orjson import orjson

from api.utils.exceptions import AuthenticationFailed, ValidationError
from api.utils.exceptions import ObjectNotFound
from apps.auth_app.models import UserVerify, User
from base import settings
from typ.address import PostalInquiryResponse

SATURN_API_KEY = config("ZOHAL_API_KEY", default="")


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


def is_verify_selector(phone: str, nation_code: str) -> bool:
    """چک کردن شماره با کد ملی درون سامانه شاهکار"""
    try:
        payload = {"mobile": phone, "national_code": nation_code}
        orjson.dumps(payload)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {SATURN_API_KEY}",
        }

        url = "https://service.zohal.io/api/v0/services/inquiry/shahkar"

        response = requests.post(url=url, json=payload, headers=headers, timeout=10)

        if response.status_code == 200:
            res_json = response.json()
            return res_json["response_body"]["data"]["matched"]
        else:
            return False
    except requests.exceptions.ConnectionError as c:
        raise ValidationError(str(c))


def verify_postal_code(postal_code: str) -> PostalInquiryResponse:
    """چک کردن کد پستی"""
    try:
        url = "https://service.zohal.io/api/v0/services/inquiry/postal_code_inquiry"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {SATURN_API_KEY}",
        }
        req_json = {"postal_code": postal_code}
        response = requests.post(url=url, json=req_json, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.ConnectionError as exc:
        raise ValidationError(str(exc)) from exc

    payload: PostalInquiryResponse = response.json()
    return payload


# def get_user_verify(*, user_id: int) -> UserVerify:
#     cache_key = "user_verify_{}".format(user_id)
#     get_value = cache.get(cache_key)
#     if get_value:
#         return get_value
#     obj = UserVerify.objects.filter(user_id=user_id).values(
#         "user_id", "nation_code", "is_verify_phone_and_nation_code"
#     )
#     if obj:
#         data = obj.last()
#         cache.set(cache_key, data, 60 * 60 * 24 * 365)
#         return data
#     else:
#         raise ObjectNotFound("User Verify not found")


def get_user_verify(*, user_id: int) -> UserVerify:
    obj = UserVerify.objects.filter(user_id=user_id).values(
        "user_id", "nation_code", "is_verify_phone_and_nation_code"
    )
    if obj:
        data = obj.last()
        return data
    else:
        raise ObjectNotFound("User Verify not found")


def get_user_obj_selector(user_id: int) -> User:
    user = User.objects.filter(id=user_id)
    if not user.exists():
        raise ObjectNotFound("User Verify not found")
    return user.first()


def get_users_by_ids_selector(*, user_ids: list[int]):
    return User.objects.filter(id__in=user_ids, is_active=True)
