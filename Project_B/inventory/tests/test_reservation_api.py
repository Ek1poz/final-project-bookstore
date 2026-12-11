import pytest
from django.test import override_settings
from rest_framework.test import APIClient

from inventory.models import CatalogItem, StockRecord, Warehouse

pytestmark = pytest.mark.django_db


@override_settings()
def test_service_token_can_reserve_inventory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("WAREHOUSE_SERVICE_TOKEN", "integration-secret")
    warehouse = Warehouse.objects.create(code="ONE", name="One")
    item = CatalogItem.objects.create(
        external_sku="BOOK-77", title="Integrated"
    )
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=10)

    client = APIClient()
    response = client.post(
        "/api/reservations/reserve/",
        {"reference": "INT-77", "items": [{"sku": "BOOK-77", "quantity": 3}]},
        format="json",
        HTTP_X_SERVICE_TOKEN="integration-secret",
    )
    assert response.status_code == 201


def test_reservation_api_rejects_missing_reference(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("WAREHOUSE_SERVICE_TOKEN", "secret")
    client = APIClient()
    response = client.post(
        "/api/reservations/confirm/",
        {},
        format="json",
        HTTP_X_SERVICE_TOKEN="secret",
    )
    assert response.status_code == 400


def test_reservation_api_rejects_invalid_service_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("WAREHOUSE_SERVICE_TOKEN", "secret")
    warehouse = Warehouse.objects.create(code="AUTH", name="Auth")
    item = CatalogItem.objects.create(external_sku="BOOK-AUTH", title="Auth")
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=10)

    client = APIClient()
    response = client.post(
        "/api/reservations/reserve/",
        {"reference": "BAD", "items": [{"sku": "BOOK-AUTH", "quantity": 1}]},
        format="json",
        HTTP_X_SERVICE_TOKEN="wrong",
    )
    assert response.status_code in (401, 403)


def test_reservation_api_rejects_insufficient_stock(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("WAREHOUSE_SERVICE_TOKEN", "secret")
    warehouse = Warehouse.objects.create(code="LOW", name="Low")
    item = CatalogItem.objects.create(external_sku="BOOK-LOW", title="Low")
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=1)

    client = APIClient()
    response = client.post(
        "/api/reservations/reserve/",
        {"reference": "LOW", "items": [{"sku": "BOOK-LOW", "quantity": 11}]},
        format="json",
        HTTP_X_SERVICE_TOKEN="secret",
    )
    assert response.status_code == 409


def test_reservation_confirm_api(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WAREHOUSE_SERVICE_TOKEN", "secret")
    warehouse = Warehouse.objects.create(code="FLOW", name="Flow")
    item = CatalogItem.objects.create(external_sku="BOOK-FLOW", title="Flow")
    stock = StockRecord.objects.create(
        warehouse=warehouse, item=item, quantity=10
    )
    client = APIClient()
    headers = {"HTTP_X_SERVICE_TOKEN": "secret"}

    reserved = client.post(
        "/api/reservations/reserve/",
        {"reference": "FLOW", "items": [{"sku": "BOOK-FLOW", "quantity": 2}]},
        format="json",
        **headers,
    )
    assert reserved.status_code == 201

    confirmed = client.post(
        "/api/reservations/confirm/",
        {"reference": "FLOW"},
        format="json",
        **headers,
    )
    assert confirmed.status_code == 200
    stock.refresh_from_db()
    assert stock.quantity == 8
