# api/v1/user/auth/services.py
from random import choice
from string import printable

from django.contrib.auth.models import update_last_login
from django.core.cache import cache
from django.db import transaction, IntegrityError
from ninja.errors import ValidationError, HttpError

from api.v1.utils.config import generate_code
from api.v1.utils.validators import normalize_phone
from apps.auth_app.tasks import (
    send_otp_phone_task,
    send_otp_forget_password_task,
    register_otp_phone_task,
)
from api.v1.user.auth.enums import OtpType
from api.v1.user.auth.exceptions import (
    AuthenticationFailed,
    UserNotFound,
    OtpCooldown,
    OtpInvalid,
    PasswordNotSame,
    OldPasswordWrong,
    UserAlreadyExists,
)
from apps.auth_app.models import User


INVALID_CREDENTIALS = "شماره موبایل یا رمز عبور اشتباه است"
OTP_TTL = 120
OTP_COOLDOWN = 60


def _otp_cache_key(otp_type: OtpType, phone: str, code: str) -> str:
    return f"otp:{otp_type.value}:{phone}={code}"


def _generate_random_password(n: int = 8):
    number_lst = [choice(printable) for i in range(n)]
    return "".join(number_lst)


@transaction.atomic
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
        raise UserAlreadyExists()
    except Exception as e:
        raise HttpError(400, str(e))


@transaction.atomic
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
        raise UserNotFound()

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
        raise UserNotFound()

    key = _otp_cache_key(OtpType.LOGIN, phone, code)

    get_cache = cache.get(key)
    if not get_cache:
        raise OtpInvalid()

    cache.delete(key)

    return user.first()


@transaction.atomic
def verify_reset_password_service(
    password: str, confirm_password: str, code: str, phone: str
):
    phone = normalize_phone(phone)

    if password != confirm_password:
        raise PasswordNotSame()

    user = User.objects.filter(phone=phone, is_active=True)
    if not user.exists():
        raise UserNotFound()

    key = _otp_cache_key(OtpType.RESET_PASSWORD, phone, code)
    get_cache = cache.get(key)
    if not get_cache:
        raise OtpInvalid()

    cache.delete(key)

    get_user = user.first()
    get_user.set_password(password)
    get_user.save(update_fields=["password", "updated_at"])

    return get_user


@transaction.atomic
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
        raise UserNotFound()

    otp_type = OtpType.REGISTER
    key = _otp_cache_key(otp_type, phone, code)

    get_cache = cache.get(key)
    if not get_cache:
        raise OtpInvalid()

    cache.delete(key)

    return user.first()


@transaction.atomic
def reset_password_service(
    old_password: str, new_password: str, confirm_password: str, user_id: int
):
    user = User.objects.filter(id=user_id).only("password", "updated_at")
    if not user.exists():
        raise UserNotFound()

    # validate new password
    if new_password != confirm_password:
        raise PasswordNotSame()

    # get user
    get_user = user.first()

    # check old password
    if not get_user.check_password(old_password):
        raise OldPasswordWrong()

    # set new password
    get_user.set_password(new_password)
    get_user.save(update_fields=["password", "updated_at"])

    result = "پسورد با موفقیت عوض شد"
    return result
