import pytest
from django.test import Client
from apps.auth_app.models import User


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def create_test_user(db):
    user = User.objects.create_user(
        phone="09123456789",
        password="TestPassword123!",
        email="a@gmail.com",
        username="09123456789",
    )
    return user


@pytest.mark.django_db
class TestAuthAPI:
    def test_user_register_success(self, client):
        payload = {
            "phone": "09112223344",
            "password": "StrongPassword123",
            "confirm_password": "StrongPassword123",
            "username": "09112223344",
            "email": "new@test.com",
        }
        response = client.post(
            "/v1/auth/user_create/", data=payload, content_type="application/json"
        )

        assert response.status_code == 201
        data = response.json()
        assert "access" in data
        assert "refresh" in data
        assert data["user"]["phone"] == "09112223344"
        assert User.objects.filter(phone="09112223344").exists()

    def test_user_register_password_mismatch(self, client):
        payload = {
            "phone": "09112223344",
            "password": "StrongPassword123",
            "username": "09112223344",
            "email": "new@test.com",
            "confirm_password": "WrongPassword",
        }
        response = client.post(
            "/v1/auth/user_create/", data=payload, content_type="application/json"
        )
        assert response.status_code == 400

    def test_login_success(self, client, create_test_user):
        payload = {"phone": "09123456789", "password": "TestPassword123!"}
        response = client.post(
            "/v1/auth/login/", data=payload, content_type="application/json"
        )
        assert response.status_code == 200
        assert "access" in response.json()

    def test_login_unsuccess(self, client, create_test_user):
        payload = {"phone": "09123456789", "password": "TestPassword"}
        response = client.post(
            "/v1/auth/login/", data=payload, content_type="application/json"
        )
        assert response.status_code == 401
