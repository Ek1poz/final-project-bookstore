from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from members.models import Reader
from shop.models import Genre, Publication

pytestmark = pytest.mark.django_db


@pytest.fixture
def catalog(db: None) -> Genre:
    genre = Genre.objects.create(title="History", slug="history")
    Publication.objects.create(
        category=genre,
        name="Ancient Kyiv",
        writer="O. Historian",
        cost=Decimal("15.25"),
        stock_hint=4,
    )
    Publication.objects.create(
        category=genre,
        name="Modern Kyiv",
        writer="L. Author",
        cost=Decimal("22.00"),
        stock_hint=0,
    )
    return genre


def test_publication_list_supports_search(catalog: Genre) -> None:
    response = APIClient().get("/api/publications/?search=Kyiv")
    assert response.status_code == 200
    assert response.json()["count"] == 2


def test_publication_list_supports_category_filter(catalog: Genre) -> None:
    response = APIClient().get(f"/api/publications/?category={catalog.pk}")
    assert response.status_code == 200
    assert response.json()["count"] == 2


def test_publication_list_supports_ordering(catalog: Genre) -> None:
    response = APIClient().get("/api/publications/?ordering=cost")
    assert response.status_code == 200
    costs = [item["cost"] for item in response.json()["results"]]
    assert costs == sorted(costs)


def test_anonymous_cannot_create_publication(catalog: Genre) -> None:
    response = APIClient().post(
        "/api/publications/",
        {
            "category_id": catalog.pk,
            "name": "Forbidden",
            "writer": "Anonymous",
            "cost": "10.00",
        },
        format="json",
    )
    assert response.status_code in (401, 403)


def test_regular_user_cannot_create_publication(catalog: Genre) -> None:
    user = Reader.objects.create_user(username="regular", password="secret")
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(
        "/api/publications/",
        {
            "category_id": catalog.pk,
            "name": "Forbidden",
            "writer": "Regular",
            "cost": "10.00",
        },
        format="json",
    )
    assert response.status_code == 403


def test_staff_can_create_publication(catalog: Genre) -> None:
    user = Reader.objects.create_user(
        username="staff", password="secret", is_staff=True
    )
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(
        "/api/publications/",
        {
            "category_id": catalog.pk,
            "name": "Allowed",
            "writer": "Manager",
            "cost": "18.50",
            "synopsis": "",
            "stock_hint": 3,
        },
        format="json",
    )
    assert response.status_code == 201
    assert Publication.objects.filter(name="Allowed").exists()


def test_invalid_publication_payload_is_rejected(catalog: Genre) -> None:
    user = Reader.objects.create_user(
        username="staff2", password="secret", is_staff=True
    )
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(
        "/api/publications/",
        {
            "category_id": catalog.pk,
            "name": "",
            "cost": "-5",
        },
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_publications_can_be_filtered_by_price() -> None:
    """?min_price and ?max_price filter the catalog API."""
    genre = Genre.objects.create(title="Prices", slug="prices")
    for name, cost in (
        ("Cheap", "5.00"),
        ("Middle", "20.00"),
        ("Expensive", "90.00"),
    ):
        Publication.objects.create(
            category=genre, name=name, writer="W", cost=cost
        )

    response = APIClient().get(
        "/api/publications/", {"min_price": 10, "max_price": 50}
    )

    assert [book["name"] for book in response.data["results"]] == ["Middle"]
