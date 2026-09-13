# TODO, move fie into api_utils
# api/v1/user/auth/exceptions.py
from typing import Any

from api.v1.utils.exception import APIError


# --- احراز هویت ---
class AuthenticationFailed(APIError):
    status_code = 401
    code = "authentication_failed"
    message = "نام کاربری یا رمز عبور اشتباه است"


class PermissionDenied(APIError):
    status_code = 403
    code = "permission_denied"
    message = "شما دسترسی لازم را ندارید"


class TokenExpired(APIError):
    status_code = 401
    code = "token_expired"
    message = "توکن منقضی شده است"


# --- کاربر ---
class UserNotFound(APIError):
    status_code = 404
    code = "user_not_found"
    message = "کاربری با این مشخصات یافت نشد"


class UserAlreadyExists(APIError):
    status_code = 409
    code = "user_already_exists"
    message = "مشخصات شما از قبل ثبت شده است"


class PasswordNotSame(APIError):
    status_code = 400
    code = "password_not_same"
    message = "پسورد یکی نیست"


class OldPasswordWrong(APIError):
    status_code = 400
    code = "old_password_wrong"
    message = "پسورد قبلی شما صحیح نیست"


# --- OTP ---
class OtpCooldown(APIError):
    status_code = 429
    code = "otp_cooldown"
    message = "لطفاً کمی صبر کنید و دوباره تلاش کنید"


class OtpInvalid(APIError):
    status_code = 400
    code = "otp_invalid"
    message = "کد وارد شده نامعتبر یا منقضی است"


class OtpMaxAttempts(APIError):
    status_code = 429
    code = "otp_max_attempts"
    message = "تعداد تلاش‌های مجاز تمام شد"


# --- عمومی ---
class ObjectNotFound(APIError):
    status_code = 404
    code = "not_found"
    message = "موردی یافت نشد"


class ValidationError(APIError):
    status_code = 422
    code = "validation_error"
    message = "داده‌های ورودی نامعتبر است"


class ServiceUnavailableError(APIError):
    status_code = 503
    code = "service_unavailable"
    message = "سرویس موقتاً در دسترس نیست"
