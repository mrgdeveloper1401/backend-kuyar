from locust import HttpUser, task, between
import random


class AuthLoadTest(HttpUser):
    # زمان صبر کاربر بین هر درخواست: بین 1 تا 3 ثانیه
    wait_time = between(1, 3)

    @task(3)
    def test_login(self):
        # شبیه‌سازی لاگین با پسورد اشتباه یا درست
        phone = f"0912{random.randint(1000000, 9999999)}"
        self.client.post(
            "/v1/auth/login/",
            json={"phone": phone, "password": "RandomPassword123"},
            name="/v1/auth/login/",
        )

    # @task(1)
    # def test_register_otp(self):
    #     phone = f"0913{random.randint(1000000, 9999999)}"
    #     self.client.post("/v1/auth/register-otp-phone/", json={
    #         "phone": phone
    #     }, name="/v1/auth/register-otp-phone/")
