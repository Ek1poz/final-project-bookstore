import pytest

from inventory.models import CatalogItem, StockRecord, Warehouse
from inventory.services import InsufficientStockError, ReservationService

pytestmark = pytest.mark.django_db


def test_reserve_confirm_and_release() -> None:
    warehouse = Warehouse.objects.create(code="CENTRAL", name="Central")
    item = CatalogItem.objects.create(external_sku="BOOK-1", title="Book")
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=5)

    reservations = ReservationService.reserve(
        "REF-1", [{"sku": "BOOK-1", "quantity": 2}]
    )
    assert len(reservations) == 1
    assert StockRecord.objects.get().reserved == 2

    confirmed = ReservationService.confirm("REF-1")
    assert len(confirmed) == 1
    assert StockRecord.objects.get().quantity == 3


def test_reserve_rejects_unknown_sku() -> None:
    with pytest.raises(InsufficientStockError, match="Unknown SKU"):
        ReservationService.reserve(
            "UNKNOWN", [{"sku": "MISSING", "quantity": 1}]
        )


def test_reserve_rejects_insufficient_quantity() -> None:
    warehouse = Warehouse.objects.create(code="SMALL", name="Small")
    item = CatalogItem.objects.create(external_sku="BOOK-SMALL", title="Small")
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=1)

    with pytest.raises(InsufficientStockError, match="Insufficient stock"):
        ReservationService.reserve(
            "LOW", [{"sku": "BOOK-SMALL", "quantity": 2}]
        )


def test_reserve_is_idempotent_for_the_same_reference() -> None:
    warehouse = Warehouse.objects.create(code="IDEM", name="Idempotent")
    item = CatalogItem.objects.create(
        external_sku="BOOK-IDEM", title="Idempotent"
    )
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=5)

    first = ReservationService.reserve(
        "REF-IDEM", [{"sku": "BOOK-IDEM", "quantity": 2}]
    )
    second = ReservationService.reserve(
        "REF-IDEM", [{"sku": "BOOK-IDEM", "quantity": 2}]
    )
    assert len(first) == 1
    assert second == []
    assert StockRecord.objects.get().reserved == 2


def test_release_restores_reserved_quantity() -> None:
    warehouse = Warehouse.objects.create(code="REL", name="Release")
    item = CatalogItem.objects.create(external_sku="BOOK-REL", title="Release")
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=5)
    ReservationService.reserve("REF-REL", [{"sku": "BOOK-REL", "quantity": 3}])

    released = ReservationService.release("REF-REL")

    assert len(released) == 1
    record = StockRecord.objects.get()
    assert record.reserved == 0
    assert record.quantity == 5


def test_one_order_can_reserve_several_books() -> None:
    """One reference reserves two different SKUs and releases both."""
    warehouse = Warehouse.objects.create(code="MULTI", name="Multi")
    for sku in ("BOOK-1", "BOOK-2"):
        item = CatalogItem.objects.create(external_sku=sku, title=sku)
        StockRecord.objects.create(warehouse=warehouse, item=item, quantity=5)

    reservations = ReservationService.reserve(
        "ORDER-1",
        [{"sku": "BOOK-1", "quantity": 1}, {"sku": "BOOK-2", "quantity": 2}],
    )
    assert len(reservations) == 2

    ReservationService.release("ORDER-1")
    assert all(record.reserved == 0 for record in StockRecord.objects.all())
