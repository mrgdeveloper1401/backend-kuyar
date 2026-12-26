# api/v1/user/user/route.py
from typing import List

from django.http import HttpRequest
from ninja.errors import HttpError
from ninja.throttling import AnonRateThrottle, AuthRateThrottle

from ninja import Router, Status, Query

from api.utils.exceptions import ValidationError
from api.v1.user.auth.schema import (
    TokenResponseSchema,
    UserCreateSchema,
    LoginSchema,
    RequestOtpPhoneResponse,
    RequestOtpPhone,
    VerifyOtpPhone,
    VerifyResetPasswordSchema,
    RegisterOtpPhoneSchema,
    MessageSchema,
    ResetPasswordSchema,
    UserVerifySchema,
    TokenPayloadSchema,
    TokenSchema,
    UserVerifyCreateSchema,
    UserOutSchema,
    TokenOutputSchema,
    RefreshInputSchema,
    UpdateUserSchema,
)
from api.v1.user.auth.seclectors import (
    user_token_verify_selector,
    get_user_verify,
    get_user_obj_selector,
    get_users_by_ids_selector,
)
from api.v1.user.auth.services import (
    user_register,
    user_login,
    request_otp,
    verify_otp,
    verify_reset_password_service,
    register_otp_phone_service,
    verify_register_otp_phone_service,
    reset_password_service,
    user_verify_services,
    update_me_services,
    cache_user_information,
)
from api.utils.authentication import AuthBearer
from api.utils.token import build_token_response, generate_access_token_by_refresh

auth_router = Router(tags=["auth"])


def extract_user_id(request) -> int | None:
    if hasattr(request, "user"):
        return request.user.id
    else:
        return None


def _extract_user(request):
    if hasattr(request, "user"):
        return request.user
    else:
        return None


@auth_router.post(
    "/user_create/",
    response={201: TokenResponseSchema},
    throttle=AnonRateThrottle("5/h"),
)
def user_create(request, data: UserCreateSchema):
    user = user_register(
        phone=data.phone,
        password=data.password,
        username=data.username,
        email=data.email,
    )
    return Status(201, build_token_response(user))


@auth_router.post(
    "/login/",
    response={200: TokenResponseSchema},
    throttle=AnonRateThrottle("5/h"),
)
def login_user(request, data: LoginSchema):
    user = user_login(phone=data.phone, password=data.password)
    return Status(200, build_token_response(user))


@auth_router.post(
    "/request_otp_phone/",
    response={200: RequestOtpPhoneResponse},
    throttle=AnonRateThrottle("5/h"),
)
def request_otp_phone(request, data: RequestOtpPhone):
    otp_time = request_otp(otp_type=data.otp_type, phone=data.phone)
    return Status(200, {"otp_time": otp_time, "message": "درخواست ارسال شد"})


@auth_router.post(
    "/verify_otp_phone/",
    response={200: TokenResponseSchema},
    throttle=AnonRateThrottle("5/h"),
)
def verify_otp_phone(request, data: VerifyOtpPhone):
    user = verify_otp(data.code, data.phone)
    return Status(200, build_token_response(user))


@auth_router.post(
    "/verify_reset_password/",
    response={200: TokenResponseSchema},
    throttle=AnonRateThrottle("5/h"),
)
def verify_reset_password(request, data: VerifyResetPasswordSchema):
    user = verify_reset_password_service(
        data.password, data.confirm_password, data.code, data.phone
    )
    return Status(200, build_token_response(user))


@auth_router.post(
    "/register-otp-phone/",
    response=RequestOtpPhoneResponse,
    throttle=AnonRateThrottle("5/h"),
)
def register_otp_phone(request, data: RegisterOtpPhoneSchema):
    otp_time = register_otp_phone_service(data.phone)
    return Status(200, {"otp_time": otp_time, "message": "درخواست ارسال شد"})


@auth_router.post(
    "/verify-otp-phone-register/",
    response=TokenResponseSchema,
    throttle=AnonRateThrottle("5/h"),
)
def verify_otp_register(request, data: VerifyOtpPhone):
    user = verify_register_otp_phone_service(data.phone, data.code)
    return Status(200, build_token_response(user))


@auth_router.post(
    "/reset-password/",
    response=MessageSchema,
    throttle=AuthRateThrottle("5/h"),
    auth=AuthBearer(),
)
def reset_password(request: HttpRequest, data: ResetPasswordSchema):
    result = reset_password_service(
        data.old_password, data.new_password, data.confirm_password, request.user.id
    )
    return Status(200, {"message": result})


@auth_router.post(
    "/user_verify/",
    response={201: UserVerifySchema, 400: MessageSchema},
    throttle=AuthRateThrottle("5/h"),
    auth=AuthBearer(),
    summary="تایید شماره ملی با شماره تلفن",
)
def user_verify(request, data: UserVerifyCreateSchema):
    user = _extract_user(request)
    res = user_verify_services(
        user_id=user.id, nation_code=data.nation_code, phone=user.phone
    )
    return Status(201, res)


@auth_router.get(
    "/user_verify",
    response={200: UserVerifySchema},
    auth=AuthBearer(),
    summary="تایید شماره ملی با شماره تلفن",
)
def show_user_verify(request):
    user_id = extract_user_id(request)
    res = get_user_verify(user_id=user_id)
    return Status(200, res)


@auth_router.post(
    "/jwt/verify/token/", response=TokenPayloadSchema, summary="بررسی توکن"
)
def check_token_verify(request: HttpRequest, data: TokenSchema):
    result = user_token_verify_selector(token=data.token)
    return Status(200, result)


@auth_router.get(
    "/me",
    response={200: UserOutSchema},
    auth=AuthBearer(),
)
def get_current_user(request):
    user = request.user
    user_data = {
        "id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role,
        "is_verified": user.is_verified,
        "is_staff": user.is_staff,
        "phone": user.phone,
        "email": user.email,
    }
    res = cache_user_information(user_data=user_data)
    return Status(200, res)


@auth_router.patch("/me", response={200: UserOutSchema}, auth=AuthBearer())
def update_me(request, data: UpdateUserSchema):
    user_id = extract_user_id(request)
    res = update_me_services(user_id=user_id, data=data.model_dump())
    return Status(200, res)


@auth_router.post("/token/refresh", response={200: TokenOutputSchema})
def refresh_token_endpoint(request, data: RefreshInputSchema):
    try:
        token = generate_access_token_by_refresh(data.refresh)
        return Status(200, token)
    except ValueError as e:
        raise HttpError(401, str(e))


@auth_router.get(
    "/deatil_user/{user_id}",
    response={200: UserOutSchema},
    summary="جزئیات یک کاربر",
    auth=AuthBearer(),
)
def detail_user(request, user_id: int):
    res = get_user_obj_selector(user_id=user_id)
    return Status(200, res)


@auth_router.get(
    "/users_batch/",
    response={200: List[UserOutSchema]},
    summary="جزئیات چند کاربر به‌صورت یکجا",
    auth=AuthBearer(),
)
def users_batch(
    request, ids: str = Query(..., description="IDs جداشده با کاما، مثلاً 1,2,3")
):
    try:
        user_ids = [int(x) for x in ids.split(",") if x.strip()]
    except ValueError:
        raise ValidationError("ids نامعتبر است")
    user_ids = user_ids[:100]  # سقف امنیتی
    res = get_users_by_ids_selector(user_ids=user_ids)
    return Status(200, res)
