# apps/auth_app/tasks.py
from celery import shared_task


@shared_task(bind=True, max_retries=2, queue="otp")
def send_otp_phone_task(self, phone: str, code: str):
    try:
        print("login otp phone")
    except Exception as e:
        self.retry(exc=e, countdown=10)


@shared_task(bind=True, max_retries=2, queue="notification")
def send_otp_forget_password_task(self, phone: str, code: str):
    try:
        print("forget password otp phone")
    except Exception as e:
        self.retry(exc=e, countdown=10)


@shared_task(bind=True, max_retries=2, queue="otp")
def register_otp_phone_task(self, phone: str, code: str):
    try:
        print("register otp phone")
    except Exception as e:
        self.retry(exc=e, countdown=10)
