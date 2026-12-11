import pytest
from rest_framework.test import APIClient

from shop.models import Genre

pytestmark = pytest.mark.django_db


def test_catalog_is_public() -> None:
    Genre.objects.create(title="Fiction", slug="fiction")
    response = APIClient().get("/api/genres/")
    assert response.status_code == 200
    assert response.json()["count"] == 1
