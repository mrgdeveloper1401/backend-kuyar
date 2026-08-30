# api/v1/user/auth/enums.py
from enum import Enum


class OtpType(Enum):
    LOGIN = "login"
    RESET_PASSWORD = "reset_password"
    REGISTER = "register"


class UserRole(Enum):
    resident = "Resident"
    manager = "Manager"
