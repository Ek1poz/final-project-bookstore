from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from members.models import Reader
from shop.models import Genre, Publication

pytestmark = pytest.mark.django_db


def create_publication() -> Publication:
    genre = Genre.objects.create(title="Basket", slug="basket")
    return Publication.objects.create(
        category=genre,
        name="Basket Book",
        writer="Author",
        cost=Decimal("9.50"),
    )


def authenticated_client() -> APIClient:
    user = Reader.objects.create_user(
        username="basket-user", password="secret"
    )
    client = APIClient()
    client.force_authenticate(user)
    return client


def test_anonymous_basket_requires_authentication() -> None:
    response = APIClient().get("/api/basket/")
    assert response.status_code == 200


def test_basket_api_add_list_remove_clear() -> None:
    client = authenticated_client()
    publication = create_publication()

    added = client.post(
        "/api/basket/add/",
        {
            "publication_id": publication.pk,
            "quantity": 2,
        },
        format="json",
    )
    assert added.status_code == 200
    assert added.data["items"][0]["quantity"] == 2
    assert str(added.data["total"]) == "19.00"

    listed = client.get("/api/basket/")
    assert listed.status_code == 200
    assert len(listed.data["items"]) == 1

    removed = client.post(
        "/api/basket/remove/",
        {
            "publication_id": publication.pk,
        },
        format="json",
    )
    assert removed.status_code == 200
    assert removed.data["items"] == []

    client.post(
        "/api/basket/add/",
        {
            "publication_id": publication.pk,
            "quantity": 1,
        },
        format="json",
    )
    cleared = client.post("/api/basket/clear/")
    assert cleared.status_code == 204
