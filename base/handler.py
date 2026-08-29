# base/handler.py
import logging

from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.http import Http404
from ninja import NinjaAPI
from ninja.errors import ValidationError as NinjaValidationError

from api.v1.user.auth.exceptions import APIError

logger = logging.getLogger(__name__)


def register_exception_handlers(api: NinjaAPI) -> None:
    # ۱. همه‌ی خطاهای دامنه با یک هندلر
    @api.exception_handler(APIError)
    def on_api_error(request, exc: APIError):
        return api.create_response(request, exc.to_dict(), status=exc.status_code)

    # ۲. خطای اعتبارسنجی خود Ninja (Pydantic) — یکسان‌سازی فرمت
    @api.exception_handler(NinjaValidationError)
    def on_validation_error(request, exc: NinjaValidationError):
        return api.create_response(
            request,
            {
                "detail": "داده‌های ورودی نامعتبر است",
                "code": "validation_error",
                "extra": {"fields": exc.errors},
            },
            status=422,
        )

    # ۳. ValidationError جنگو (مثلاً از validate_password)
    @api.exception_handler(DjangoValidationError)
    def on_django_validation_error(request, exc: DjangoValidationError):
        return api.create_response(
            request,
            {
                "detail": "داده‌های ورودی نامعتبر است",
                "code": "validation_error",
                "extra": {
                    "fields": exc.message_dict
                    if hasattr(exc, "message_dict")
                    else exc.messages
                },
            },
            status=422,
        )

    # ۴. get_object_or_404 و مشابه
    @api.exception_handler(Http404)
    def on_not_found(request, exc):
        return api.create_response(
            request, {"detail": "موردی یافت نشد", "code": "not_found"}, status=404
        )

    # ۵. تخلف از constraint دیتابیس
    @api.exception_handler(IntegrityError)
    def on_integrity_error(request, exc):
        logger.warning("IntegrityError: %s", exc, exc_info=True)
        return api.create_response(
            request,
            {"detail": "این رکورد از قبل وجود دارد", "code": "conflict"},
            status=409,
        )

    # ۶. تور نهایی — نباید استک‌تریس به کاربر برسد
    @api.exception_handler(Exception)
    def on_unhandled(request, exc):
        logger.exception("Unhandled error on %s", request.path)
        if settings.DEBUG:
            raise exc  # در حالت توسعه صفحه‌ی دیباگ جنگو نمایش داده شود
        return api.create_response(
            request,
            {"detail": "خطای داخلی سرور", "code": "internal_error"},
            status=500,
        )
