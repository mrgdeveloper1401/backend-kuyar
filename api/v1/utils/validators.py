# TODO, move into module folder

# api/v1/utils/validators.py
from ninja.errors import HttpError


def normalize_phone(phone: str):
    if not phone.startswith("09"):
        raise HttpError(400, "phone number must be start 09")
    return phone
