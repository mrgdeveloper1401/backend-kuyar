# api/v1/user/auth/services.py
from random import choice
from string import printable

from django.contrib.auth.models import update_last_login
from django.core.cache import cache
from django.db import IntegrityError
from ninja.errors import HttpError

from api.utils.config import generate_code
from api.utils.validators import normalize_phone
from api.v1.user.auth.seclectors import is_verify_selector, get_user_obj_selector
from apps.auth_app.tasks import (
    send_otp_phone_task,
    send_otp_forget_password_task,
    register_otp_phone_task,
)
from api.v1.user.auth.enums import OtpType
from api.utils.exceptions import (
    AuthenticationFailed,
    OtpCooldown,
    ObjectNotFound,
    ValidationError,
    ObjectAlreadyExists,
)
from apps.auth_app.models import User, UserVerify

INVALID_CREDENTIALS = "شماره موبایل یا رمز عبور اشتباه است"
OTP_TTL = 120
OTP_COOLDOWN = 60
USER_ME_TTL = 60 * 60 * 24 * 30


def _otp_cache_key(otp_type: OtpType, phone: str, code: str) -> str:
    return f"otp:{otp_type.value}:{phone}={code}"


def _generate_random_password(n: int = 8):
    number_lst = [choice(printable) for i in range(n)]
    return "".join(number_lst)


def user_register(
    *, phone: str, password: str, username: str | None = None, email: str | None = None
) -> User:
    phone = normalize_phone(phone)
    username = username or phone

    # validate_password(password)

    try:
        return User.objects.create_user(
            username=username, email=email, phone=phone, password=password
        )
    except IntegrityError as exc:
        raise ObjectAlreadyExists()
    except Exception as e:
        raise HttpError(400, str(e))


def user_login(*, phone: str, password: str) -> User:
    phone = normalize_phone(phone)
    user = User.objects.filter(phone=phone).first()

    if user is None:
        User().set_password(password)
        raise AuthenticationFailed(INVALID_CREDENTIALS)

    if not user.check_password(password):
        raise AuthenticationFailed(INVALID_CREDENTIALS)

    if not user.is_active:
        raise AuthenticationFailed(message="حساب کاربری غیرفعال است")

    update_last_login(None, user)
    return user


def request_otp(*, otp_type: OtpType, phone: str):
    phone = normalize_phone(phone)

    if not User.objects.filter(phone=phone, is_active=True).exists():
        raise ObjectNotFound()

    code = generate_code()

    key = _otp_cache_key(otp_type, phone, code)
    cooldown_key = f"{key}:cooldown"

    if not cache.add(cooldown_key, 1, timeout=OTP_COOLDOWN):
        raise OtpCooldown(message="لطفاً به مدت ۲ دقیقه صبر کنید")

    cache.set(key, code, timeout=OTP_TTL)

    task = (
        send_otp_phone_task
        if otp_type is OtpType.LOGIN
        else send_otp_forget_password_task
    )
    task.delay(phone=phone, code=code)

    return OTP_TTL


def verify_otp(code: str, phone: str):
    phone = normalize_phone(phone)

    user = User.objects.filter(phone=phone, is_active=True)
    if not user.exists():
        raise ObjectNotFound()

    key = _otp_cache_key(OtpType.LOGIN, phone, code)

    get_cache = cache.get(key)
    if not get_cache:
        raise ObjectNotFound()

    cache.delete(key)

    # update field is_verify
    user.update(is_verified=True)

    return user.first()


def verify_reset_password_service(
    password: str, confirm_password: str, code: str, phone: str
):
    phone = normalize_phone(phone)

    if password != confirm_password:
        raise ValidationError()

    user = User.objects.filter(phone=phone, is_active=True)
    if not user.exists():
        raise ObjectNotFound()

    key = _otp_cache_key(OtpType.RESET_PASSWORD, phone, code)
    get_cache = cache.get(key)
    if not get_cache:
        raise ObjectNotFound()

    cache.delete(key)

    get_user = user.first()
    get_user.set_password(password)
    get_user.save(update_fields=["password", "updated_at"])

    return get_user


def register_otp_phone_service(phone: str):
    phone = normalize_phone(phone)

    user = User.objects.filter(phone=phone, is_active=True)
    if not user.exists():
        password = _generate_random_password()
        email = f"{phone}@gmail.com"
        User.objects.create_user(
            phone=phone, username=phone, password=password, email=email
        )

    otp_type = OtpType.REGISTER
    code = generate_code()
    key = _otp_cache_key(otp_type, phone, code)
    cooldown_key = f"{key}:cooldown"

    if not cache.add(cooldown_key, 1, timeout=OTP_COOLDOWN):
        raise OtpCooldown(message="لطفاً به مدت ۲ دقیقه صبر کنید")

    cache.set(key, code, timeout=OTP_TTL)

    register_otp_phone_task.delay(phone, code)

    return OTP_TTL


def verify_register_otp_phone_service(phone: str, code: str):
    phone = normalize_phone(phone)

    user = User.objects.filter(phone=phone, is_active=True)
    if not user.exists():
        raise ObjectNotFound()

    otp_type = OtpType.REGISTER
    key = _otp_cache_key(otp_type, phone, code)

    get_cache = cache.get(key)
    if not get_cache:
        raise ObjectNotFound()

    cache.delete(key)

    # update field verify
    user.update(is_verified=True)

    return user.first()


def reset_password_service(
    old_password: str, new_password: str, confirm_password: str, user_id: int
):
    user = User.objects.filter(id=user_id).only("password", "updated_at")
    if not user.exists():
        raise ObjectNotFound()

    # validate new password
    if new_password != confirm_password:
        raise ValidationError()

    # get user
    get_user = user.first()

    # check old password
    if not get_user.check_password(old_password):
        raise ValidationError()

    # set new password
    get_user.set_password(new_password)
    get_user.save(update_fields=["password", "updated_at"])

    result = "پسورد با موفقیت عوض شد"
    return result


def user_verify_services(*, user_id, nation_code, phone):
    if UserVerify.objects.filter(
        user_id=user_id, nation_code=nation_code, is_verify_phone_and_nation_code=True
    ).exists():
        raise ObjectAlreadyExists("از قبل درخواست دادید")

    is_verify = is_verify_selector(nation_code=nation_code, phone=phone)

    return UserVerify.objects.create(
        user_id=user_id,
        nation_code=nation_code,
        is_verify_phone_and_nation_code=is_verify,
    )


def update_me_services(user_id: int, data: dict) -> User:
    user = get_user_obj_selector(user_id=user_id)
    for field, value in data.items():
        if hasattr(user, field):
            if value is not None and hasattr(user, field):
                setattr(user, field, value)
    user.save()
    return user


def cache_user_information(user_data: dict):
    cache_key = f"user_me_{user_data['id']}"
    cache_value = cache.get(cache_key)
    if cache_value:
        return cache_value
    else:
        cache.set(cache_key, user_data, timeout=USER_ME_TTL)
        return user_data
