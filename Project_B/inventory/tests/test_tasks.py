from datetime import timedelta

import pytest
from django.utils import timezone

from inventory.models import CatalogItem, Reservation, StockRecord, Warehouse
from inventory.tasks import expire_reservations

pytestmark = pytest.mark.django_db


def test_expire_reservations_task() -> None:
    warehouse = Warehouse.objects.create(code="EXP", name="Expired")
    item = CatalogItem.objects.create(external_sku="BOOK-EXP", title="Expired")
    stock = StockRecord.objects.create(
        warehouse=warehouse, item=item, quantity=5
    )
    Reservation.objects.create(
        reference="OLD",
        sku="BOOK-EXP",
        quantity=2,
        expires_at=timezone.now() - timedelta(minutes=1),
    )

    count = expire_reservations.run()

    assert count == 1
    stock.refresh_from_db()
    assert stock.reserved == 0
