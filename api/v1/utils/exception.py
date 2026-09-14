# TODO, remove file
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
