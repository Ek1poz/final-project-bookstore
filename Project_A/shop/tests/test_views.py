from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from shop.models import Genre, Publication

pytestmark = pytest.mark.django_db


@pytest.fixture
def publication(db: None) -> Publication:
    genre = Genre.objects.create(title="Test", slug="test")
    return Publication.objects.create(
        category=genre,
        name="Test Book",
        writer="Test Writer",
        cost=Decimal("12.50"),
    )


def test_index_page_contains_publication(publication: Publication) -> None:
    response = Client().get(reverse("shop:index"))
    assert response.status_code == 200
    assert b"Test Book" in response.content


def test_detail_page_contains_publication(publication: Publication) -> None:
    response = Client().get(reverse("shop:detail", args=[publication.pk]))
    assert response.status_code == 200
    assert b"Test Writer" in response.content


def test_search_filters_publications(publication: Publication) -> None:
    response = Client().get(reverse("shop:index"), {"q": "Test"})
    assert response.status_code == 200
    assert response.context["publications"][0].pk == publication.pk


def test_basket_add_remove_and_clear(publication: Publication) -> None:
    client = Client()
    response = client.post(
        reverse("shop:basket_add", args=[publication.pk]), {"quantity": "2"}
    )
    assert response.status_code == 302
    response = client.get(reverse("shop:basket"))
    assert b"2" in response.content
    response = client.post(
        reverse("shop:basket_remove", args=[publication.pk])
    )
    assert response.status_code == 302
    response = client.post(reverse("shop:basket_clear"))
    assert response.status_code == 302


def test_health_endpoint() -> None:
    response = Client().get(reverse("shop:health"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.django_db
def test_login_redirects_to_catalog() -> None:
    """After login the reader lands on the catalog, not on a 404 page."""
    from members.models import Reader

    Reader.objects.create_user(username="reader", password="Strong-pass-123")
    response = Client().post(
        reverse("members:login"),
        {"username": "reader", "password": "Strong-pass-123"},
    )
    assert response.url == reverse("shop:index")


@pytest.mark.django_db
def test_catalog_is_translated_to_ukrainian() -> None:
    """The language switcher shows the catalog in Ukrainian."""
    client = Client()
    client.post(reverse("set_language"), {"language": "uk", "next": "/"})
    assert "Каталог" in client.get(reverse("shop:index")).content.decode()
