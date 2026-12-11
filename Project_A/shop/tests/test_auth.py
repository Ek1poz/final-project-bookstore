import pytest
from django.test import Client
from django.urls import reverse

from members.models import Reader

pytestmark = pytest.mark.django_db


def test_registration_creates_reader() -> None:
    response = Client().post(
        reverse("members:register"),
        {
            "username": "new-reader",
            "password1": "Strong-pass-123",
            "password2": "Strong-pass-123",
            "email": "reader@example.com",
            "phone": "",
            "preferred_language": "en",
        },
    )
    assert response.status_code == 302
    assert Reader.objects.filter(username="new-reader").exists()


def test_login_accepts_reader_credentials() -> None:
    Reader.objects.create_user(
        username="login-reader", password="Strong-pass-123"
    )
    response = Client().post(
        reverse("members:login"),
        {
            "username": "login-reader",
            "password": "Strong-pass-123",
        },
    )
    assert response.status_code == 302


def test_register_api_creates_reader_and_profile_requires_auth() -> None:
    client = Client()
    response = client.post(
        "/api/auth/register-api/",
        {
            "username": "api-reader",
            "password": "Strong-pass-123",
            "email": "api@example.com",
        },
        content_type="application/json",
    )
    assert response.status_code == 201
    assert Reader.objects.filter(username="api-reader").exists()

    profile = client.get("/api/auth/profile/")
    assert profile.status_code in (401, 403)
