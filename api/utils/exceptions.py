# api/utils/exceptions.py
from typing import Any


class APIError(Exception):
    """کلاس پایه‌ی همه‌ی خطاهای دامنه"""

    status_code: int = 400
    code: str = "error"
    message: str = "خطایی رخ داد"

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        extra: dict[str, Any] | None = None,
    ):
        self.message = message or self.message
        self.code = code or self.code
        self.extra = extra or {}
        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        payload = {"detail": self.message, "code": self.code}
        if self.extra:
            payload["extra"] = self.extra
        return payload


class PermissionDenied(APIError):
    status_code = 403
    code = "permission_denied"
    message = "شما دسترسی لازم را ندارید"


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


class AuthenticationFailed(APIError):
    status_code = 401
    code = "authentication_error"
    message = "عدم احراز هویت"


class OtpCooldown(APIError):
    status_code = 400
    code = "otp_cooldown"
    message = "لطفا برای درخواست کد صبر کنید"


class ObjectAlreadyExists(APIError):
    status_code = 400
    code = "object_already_exists"
    message = "ابجکت از قبل وجود دارد"
