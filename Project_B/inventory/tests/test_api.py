import pytest
from rest_framework.test import APIClient

from accounts.models import WarehouseUser
from inventory.models import CatalogItem, StockRecord, Warehouse

pytestmark = pytest.mark.django_db


def test_stock_filter_requires_authentication() -> None:
    response = APIClient().get("/api/stock/")
    assert response.status_code in (401, 403)


def test_stock_list_for_authenticated_user(
    django_user_model: type[WarehouseUser],
) -> None:
    user = django_user_model.objects.create_user(
        username="warehouse", password="secret"
    )
    warehouse = Warehouse.objects.create(code="L1", name="Main")
    item = CatalogItem.objects.create(external_sku="BOOK-2", title="Book")
    StockRecord.objects.create(warehouse=warehouse, item=item, quantity=8)
    client = APIClient()
    client.force_authenticate(user)
    response = client.get("/api/stock/?sku=BOOK-2")
    assert response.status_code == 200
    assert response.json()["count"] == 1


def test_analytics_endpoint_requires_authentication() -> None:
    response = APIClient().get("/api/stock/analytics/")
    assert response.status_code in (401, 403)
