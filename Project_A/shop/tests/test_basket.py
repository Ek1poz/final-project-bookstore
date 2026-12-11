from decimal import Decimal

import pytest
from django.test import RequestFactory

from shop.basket import Basket
from shop.models import Genre, Publication

pytestmark = pytest.mark.django_db


def test_basket_add_remove_and_clear() -> None:
    request = RequestFactory().get("/")
    request.session = {}
    genre = Genre.objects.create(title="Fantasy", slug="fantasy")
    publication = Publication.objects.create(
        category=genre,
        name="One",
        writer="Writer",
        cost=Decimal("12.00"),
    )
    basket = Basket(request)
    basket.add(publication, quantity=2)
    assert basket.total == Decimal("24.00")
    basket.remove(publication)
    assert basket.total == Decimal("0")
