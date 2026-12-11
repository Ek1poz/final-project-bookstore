from unittest.mock import MagicMock, patch

import pytest
from django.test import override_settings
from rest_framework.test import APIClient

from members.models import Reader
from shop.models import Genre, Publication

pytestmark = pytest.mark.django_db


@override_settings(
    WAREHOUSE_API_URL="http://warehouse/api", WAREHOUSE_TIMEOUT_SECONDS=1
)
@patch("shop.integrations.requests.request")
def test_purchase_api_calls_warehouse_with_idempotency(
    mock_request: MagicMock,
) -> None:
    user = Reader.objects.create_user(username="buyer", password="secret")
    genre = Genre.objects.create(title="Integration", slug="integration")
    publication = Publication.objects.create(
        category=genre,
        name="Integration Book",
        writer="Writer",
        cost="10.00",
    )
    mock_request.return_value.status_code = 201
    mock_request.return_value.content = b"{}"
    mock_request.return_value.json.return_value = []

    client = APIClient()
    client.force_authenticate(user)
    response = client.post(
        "/api/purchases/",
        {
            "recipient": "Test Reader",
            "email": "reader@example.com",
            "items": [{"publication": publication.pk, "copies": 2}],
        },
        format="json",
    )

    assert response.status_code in (201, 503)
    assert mock_request.call_count >= 1
    headers = mock_request.call_args.kwargs["headers"]
    assert "Idempotency-Key" in headers
    assert "X-Request-ID" in headers


@patch("shop.integrations.requests.request")
def test_warehouse_html_error_returns_user_friendly_value_error(
    mock_request: MagicMock,
) -> None:
    mock_request.return_value.status_code = 403
    mock_request.return_value.content = b"<html><body>Forbidden</body></html>"
    mock_request.return_value.text = "<html><body>Forbidden</body></html>"
    mock_request.return_value.json.side_effect = ValueError("not JSON")

    from shop.integrations import WarehouseClient

    try:
        WarehouseClient().reserve(
            "REF-HTML", [{"sku": "BOOK-1", "quantity": 1}]
        )
    except ValueError as error:
        assert str(error) == "Warehouse rejected reservation"
    else:
        raise AssertionError("Expected warehouse error")


def _api_client_and_book() -> tuple[APIClient, Publication]:
    """Return an authenticated API client and a publication."""
    user = Reader.objects.create_user(username="api-buyer", password="secret")
    genre = Genre.objects.create(title="Api", slug="api")
    publication = Publication.objects.create(
        category=genre, name="Api Book", writer="W", cost="7.50"
    )
    client = APIClient()
    client.force_authenticate(user)
    return client, publication


@patch("shop.services.WarehouseClient")
def test_repeat_api_purchases_get_unique_references(
    warehouse: MagicMock,
) -> None:
    """Ordering the same book twice creates two purchases."""
    client, publication = _api_client_and_book()
    body = {
        "recipient": "R",
        "email": "r@example.com",
        "items": [{"publication": publication.pk, "copies": 1}],
    }
    first = client.post("/api/purchases/", body, format="json")
    second = client.post("/api/purchases/", body, format="json")
    assert first.status_code == second.status_code == 201
    assert first.data["reference"] != second.data["reference"]


@patch("shop.services.WarehouseClient")
def test_api_purchase_validates_items(warehouse: MagicMock) -> None:
    """Unknown publications and bad quantities return 400, not 500."""
    client, publication = _api_client_and_book()
    for items in (
        [],
        [{"publication": 999999, "copies": 1}],
        [{"publication": publication.pk, "copies": 0}],
    ):
        response = client.post(
            "/api/purchases/",
            {"recipient": "R", "email": "r@example.com", "items": items},
            format="json",
        )
        assert response.status_code == 400
    warehouse.return_value.reserve.assert_not_called()


@patch("shop.services.WarehouseClient")
def test_api_purchase_maps_warehouse_errors(warehouse: MagicMock) -> None:
    """Stock rejection is 409 and an unavailable warehouse is 503."""
    from shop.integrations import WarehouseUnavailable
    from shop.models import Purchase

    client, publication = _api_client_and_book()
    body = {
        "recipient": "R",
        "email": "r@example.com",
        "items": [{"publication": publication.pk, "copies": 1}],
    }
    warehouse.return_value.reserve.side_effect = ValueError(
        "Insufficient stock"
    )
    assert (
        client.post("/api/purchases/", body, format="json").status_code == 409
    )
    warehouse.return_value.reserve.side_effect = WarehouseUnavailable("down")
    assert (
        client.post("/api/purchases/", body, format="json").status_code == 503
    )
    assert not Purchase.objects.exists()


@patch(
    "shop.services.PurchaseLine.objects.bulk_create",
    side_effect=RuntimeError("db down"),
)
@patch("shop.services.WarehouseClient")
def test_api_purchase_releases_reservation_when_save_fails(
    warehouse: MagicMock, _bulk_create: MagicMock
) -> None:
    """A failed database write releases the warehouse reservation."""
    client, publication = _api_client_and_book()
    body = {
        "recipient": "R",
        "email": "r@example.com",
        "items": [{"publication": publication.pk, "copies": 1}],
    }
    with pytest.raises(RuntimeError):
        client.post("/api/purchases/", body, format="json")
    warehouse.return_value.release.assert_called_once()


@patch("shop.services.WarehouseClient")
def test_api_purchase_cannot_be_modified_or_deleted(
    warehouse: MagicMock,
) -> None:
    """Purchases are read-only after creation through the API."""
    client, publication = _api_client_and_book()
    created = client.post(
        "/api/purchases/",
        {
            "recipient": "R",
            "email": "r@example.com",
            "items": [{"publication": publication.pk, "copies": 1}],
        },
        format="json",
    )
    url = f"/api/purchases/{created.data['id']}/"
    assert (
        client.patch(url, {"recipient": "X"}, format="json").status_code == 405
    )
    assert client.delete(url).status_code == 405
