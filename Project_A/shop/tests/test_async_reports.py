from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from shop.models import Genre, Publication

pytestmark = pytest.mark.django_db


def test_async_genre_report() -> None:
    Genre.objects.create(title="Async Genre", slug="async-genre")
    response = Client().get(reverse("shop:genre_report"))
    assert response.status_code == 200
    assert b"Async Genre" in response.content


def test_async_publication_report() -> None:
    genre = Genre.objects.create(title="Report", slug="report")
    Publication.objects.create(
        category=genre,
        name="Low Stock Async",
        writer="Writer",
        cost=Decimal("12.00"),
        stock_hint=2,
    )
    response = Client().get(reverse("shop:publication_report_async"))
    assert response.status_code == 200
    assert b"Low Stock Async" in response.content


def test_async_publication_detail() -> None:
    genre = Genre.objects.create(title="Detail", slug="detail")
    publication = Publication.objects.create(
        category=genre,
        name="Async Detail",
        writer="Writer",
        cost=Decimal("20.00"),
    )
    response = Client().get(
        reverse("shop:publication_detail_async", args=[publication.pk])
    )
    assert response.status_code == 200
    assert b"Async Detail" in response.content


def test_async_publication_detail_missing() -> None:
    response = Client().get(
        reverse("shop:publication_detail_async", args=[999999])
    )
    assert response.status_code == 404
