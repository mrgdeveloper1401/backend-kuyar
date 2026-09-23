from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    # Call REST framework's default exception handler first,
    # to get the standard error response.
    response = exception_handler(exc, context)

    if response is None:
        return None

    code = getattr(exc, "default_code", None)

    response.data = {
        "detail": _extract_detail(response.data),
        "code": code,
    }

    return response


def _extract_detail(data):
    """
    خروجی DRF می‌تونه شکل‌های مختلفی داشته باشه:
      - {"detail": "..."}                     -> auth/permission errors
      - {"field": ["msg1", "msg2"], ...}      -> validation errors
      - ["msg1", "msg2"]                       -> non_field_errors
    این تابع همه رو به یک شکل قابل‌پیش‌بینی تبدیل می‌کنه.
    """
    if isinstance(data, dict):
        # فقط یک پیام detail
        if "detail" in data and len(data) == 1:
            return data["detail"]
        # حالت validation: چند فیلد
        return data
    if isinstance(data, list):
        return data
    return str(data)
