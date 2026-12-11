from decimal import Decimal

import pytest

from shop.models import Genre, Publication, Purchase

pytestmark = pytest.mark.django_db


def test_publication_and_purchase() -> None:
    genre = Genre.objects.create(title="Science", slug="science")
    publication = Publication.objects.create(
        category=genre,
        name="Distributed Systems",
        writer="A. Author",
        cost=Decimal("29.50"),
        stock_hint=5,
    )
    purchase = Purchase.objects.create(
        recipient="Test Reader",
        email="reader@example.com",
        reference="ORD-TEST",
    )
    assert str(publication) == "Distributed Systems — A. Author"
    assert purchase.total() == 0
