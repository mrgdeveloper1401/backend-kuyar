# api/v1/user/auth/schemas.py
from datetime import datetime
from typing import Optional, Union

from ninja import Schema, Field, ModelSchema
from ninja.errors import HttpError
from pydantic import model_validator

from api.v1.user.auth.enums import OtpType, UserRole
from apps.auth_app.models import User, UserVerify


class UserCreateSchema(ModelSchema):
    confirm_password: str = Field(
        ..., title="Password", description="Password to verify"
    )
    username: Optional[str] = Field(None, title="Username", description="Username")

    class Meta:
        model = User
        fields = ("phone", "email", "password")

    @model_validator(mode="after")
    def password_match(self):
        if self.password != self.confirm_password:
            raise HttpError(status_code=400, message="Passwords do not match")
        return self


class TokenResponseSchema(Schema):
    refresh: str
    access: str
    access_token_life_time: datetime
    refresh_token_life_time: datetime
    user: UserResponseSchema


class UserResponseSchema(Schema):
    phone: str
    username: Optional[str] = None
    email: str
    role: UserRole
    is_staff: bool


class MessageSchema(Schema):
    message: str


class LoginSchema(ModelSchema):
    class Meta:
        model = User
        fields = ("phone", "password")


class RequestOtpPhone(ModelSchema):
    otp_type: OtpType

    class Meta:
        model = User
        fields = ("phone",)


class RequestOtpPhoneResponse(Schema):
    otp_time: int
    message: str


class VerifyOtpPhone(ModelSchema):
    code: str = Field(..., max_length=8, title="Code")

    class Meta:
        model = User
        fields = ("phone",)


class VerifyResetPasswordSchema(ModelSchema):
    password: str = Field(..., title="Password", min_length=8, max_length=128)
    confirm_password: str = Field(..., title="Password", min_length=8, max_length=128)
    code: str = Field(..., max_length=8, title="Code")

    class Meta:
        model = User
        fields = ("phone",)


class RegisterOtpPhoneSchema(ModelSchema):
    class Meta:
        model = User
        fields = ("phone",)


class ResetPasswordSchema(Schema):
    old_password: str = Field(..., title="Old password")
    new_password: str = Field(..., title="New password")
    confirm_password: str = Field(..., title="New password")


class UserVerifySchema(ModelSchema):
    class Meta:
        model = UserVerify
        fields = ("user", "nation_code", "is_verify_phone_and_nation_code")


class UserVerifyCreateSchema(Schema):
    nation_code: str


class TokenPayloadSchema(Schema):
    token_type: str
    exp: int
    iat: int
    jti: str
    user_id: Union[str, int]


class TokenSchema(Schema):
    token: str


class UserOutSchema(Schema):
    id: int
    phone: str
    username: Optional[str] = None
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: str
    is_verified: bool
    is_staff: bool


class UpdateUserSchema(ModelSchema):
    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "username")


class RefreshInputSchema(Schema):
    refresh: str


class TokenOutputSchema(Schema):
    access: str
    access_token_life_time: datetime


class UpdateProfileSchema(ModelSchema):
    class Meta:
        model = User
        fields = ("email", "username")
