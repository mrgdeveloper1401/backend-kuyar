# apps/auth_app/tasks.py
from celery import shared_task
from decouple import config

from base.utils.kavenegar import send_lookup_sms


KAVE_OTP_TEMPLATE = config("KAVE_OTP_TEMPLATE", cast=str)
KAVE_FORGET_TEMPLATE = config("KAVE_FORGET_TEMPLATE", cast=str)
KAVE_REGISTER_TEMPLATE = config("KAVE_REGISTER_TEMPLATE", cast=str)


@shared_task(bind=True, max_retries=2, queue="otp")
def send_otp_phone_task(self, phone: str, code: str):
    try:
        send_lookup_sms(receptor=phone, token=code, template=KAVE_OTP_TEMPLATE)
    except Exception as e:
        self.retry(exc=e, countdown=10)


@shared_task(bind=True, max_retries=2, queue="otp")
def send_otp_forget_password_task(self, phone: str, code: str):
    try:
        send_lookup_sms(receptor=phone, token=code, template=KAVE_FORGET_TEMPLATE)
    except Exception as e:
        self.retry(exc=e, countdown=10)


@shared_task(bind=True, max_retries=2, queue="otp")
def register_otp_phone_task(self, phone: str, code: str):
    try:
        send_lookup_sms(receptor=phone, token=code, template=KAVE_REGISTER_TEMPLATE)
    except Exception as e:
        self.retry(exc=e, countdown=10)
