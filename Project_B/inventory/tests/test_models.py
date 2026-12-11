import pytest

from inventory.models import CatalogItem, StockRecord, Warehouse

pytestmark = pytest.mark.django_db


def test_available_stock() -> None:
    warehouse = Warehouse.objects.create(code="KYIV", name="Kyiv Hub")
    item = CatalogItem.objects.create(
        external_sku="BOOK-1", title="Testing Django"
    )
    stock = StockRecord.objects.create(
        warehouse=warehouse,
        item=item,
        quantity=10,
        reserved=3,
    )
    assert stock.available == 7
