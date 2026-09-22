# api/utils/validators.py
from api.utils.exceptions import ValidationError


def normalize_phone(phone: str):
    if not phone.startswith("09"):
        raise ValidationError("phone number must be start 09")
    return phone
