"""Test payment flow security and state transitions."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from django.test import Client, override_settings
from django.urls import reverse

from members.models import Reader
from shop.models import Genre, Publication, Purchase

pytestmark = pytest.mark.django_db


def create_purchase(
    customer: Reader | None = None, payment_reference: str = ""
) -> Purchase:
    """Create a reserved purchase with one line."""
    genre = Genre.objects.create(title="Payments", slug="payments")
    publication = Publication.objects.create(
        category=genre,
        name="Paid Book",
        writer="Author",
        cost="10.00",
    )
    purchase = Purchase.objects.create(
        customer=customer,
        recipient="Reader",
        email="reader@example.com",
        reference="PAY-1",
        state=Purchase.State.RESERVED,
        payment_reference=payment_reference,
    )
    purchase.lines.create(
        publication=publication, unit_price="10.00", copies=1
    )
    return purchase


def owner_client() -> tuple[Client, Reader]:
    """Return a client logged in as a purchase owner."""
    user = Reader.objects.create_user(username="owner", password="secret")
    client = Client()
    client.force_login(user)
    return client, user


def guest_client_for(purchase: Purchase) -> Client:
    """Return an anonymous client whose session owns the purchase."""
    client = Client()
    session = client.session
    session["purchase_ids"] = [purchase.pk]
    session.save()
    return client


@pytest.mark.parametrize(
    "url_name", ["payment", "payment_completed", "payment_cancelled"]
)
def test_foreign_purchase_is_hidden(url_name: str) -> None:
    """A visitor who does not own the purchase gets 404."""
    _, owner = owner_client()
    purchase = create_purchase(customer=owner)
    stranger = Client()
    stranger.force_login(
        Reader.objects.create_user(username="stranger", password="secret")
    )

    assert (
        stranger.get(
            reverse(f"shop:{url_name}", args=[purchase.pk])
        ).status_code
        == 404
    )
    assert (
        Client()
        .get(reverse(f"shop:{url_name}", args=[purchase.pk]))
        .status_code
        == 404
    )
    purchase.refresh_from_db()
    assert purchase.state == Purchase.State.RESERVED


@override_settings(STRIPE_SECRET_KEY="")
def test_completed_url_does_not_mark_paid_without_stripe() -> None:
    """The success URL alone never marks a purchase as paid."""
    client, owner = owner_client()
    purchase = create_purchase(customer=owner)
    response = client.get(
        reverse("shop:payment_completed", args=[purchase.pk]),
        {"session_id": "cs_fake"},
    )
    assert response.status_code == 302
    purchase.refresh_from_db()
    assert purchase.state == Purchase.State.RESERVED


@override_settings(STRIPE_SECRET_KEY="")
@patch("shop.views.WarehouseClient")
def test_demo_payment_post_marks_paid_and_confirms(
    warehouse: MagicMock,
) -> None:
    """Without a payment provider, an explicit POST confirms the purchase."""
    purchase = create_purchase()
    client = guest_client_for(purchase)
    response = client.post(reverse("shop:payment", args=[purchase.pk]))
    assert response.status_code == 200
    purchase.refresh_from_db()
    assert purchase.state == Purchase.State.PAID
    warehouse.return_value.confirm.assert_called_once_with("PAY-1")


@override_settings(STRIPE_SECRET_KEY="sk_test_x")
@patch("shop.views.WarehouseClient")
@patch("stripe.checkout.Session.retrieve")
def test_stripe_confirmation_requires_paid_session(
    retrieve: MagicMock, warehouse: MagicMock
) -> None:
    """The purchase is paid only if Stripe confirms the session."""
    client, owner = owner_client()
    purchase = create_purchase(customer=owner, payment_reference="cs_test_123")
    url = reverse("shop:payment_completed", args=[purchase.pk])

    assert client.get(url, {"session_id": "cs_other"}).status_code == 400

    retrieve.return_value = SimpleNamespace(payment_status="unpaid")
    assert client.get(url, {"session_id": "cs_test_123"}).status_code == 302
    purchase.refresh_from_db()
    assert purchase.state == Purchase.State.RESERVED

    retrieve.return_value = SimpleNamespace(payment_status="paid")
    response = client.get(url, {"session_id": "cs_test_123"})
    assert response.status_code == 200
    purchase.refresh_from_db()
    assert purchase.state == Purchase.State.PAID
    assert purchase.payment_reference == "cs_test_123"
    warehouse.return_value.confirm.assert_called_once_with("PAY-1")


@patch("shop.views.WarehouseClient")
def test_payment_cancellation_updates_state(warehouse: MagicMock) -> None:
    """The owner can cancel an unpaid purchase, which releases stock."""
    purchase = create_purchase()
    client = guest_client_for(purchase)
    response = client.get(
        reverse("shop:payment_cancelled", args=[purchase.pk])
    )
    assert response.status_code == 200
    purchase.refresh_from_db()
    assert purchase.state == Purchase.State.CANCELLED
    warehouse.return_value.release.assert_called_once_with("PAY-1")


@patch("shop.views.WarehouseClient")
def test_paid_purchase_cannot_be_cancelled(warehouse: MagicMock) -> None:
    """Cancelling a paid purchase keeps it paid."""
    client, owner = owner_client()
    purchase = create_purchase(customer=owner)
    Purchase.objects.filter(pk=purchase.pk).update(state=Purchase.State.PAID)
    client.get(reverse("shop:payment_cancelled", args=[purchase.pk]))
    purchase.refresh_from_db()
    assert purchase.state == Purchase.State.PAID
    warehouse.return_value.release.assert_not_called()


@patch("shop.views.notify_order")
@patch("shop.services.WarehouseClient")
def test_web_checkout_creates_purchase_and_opens_payment(
    warehouse: MagicMock, notify: MagicMock
) -> None:
    """Checkout reserves stock and opens the payment page."""
    genre = Genre.objects.create(title="Web", slug="web")
    book = Publication.objects.create(
        category=genre, name="Web Book", writer="W", cost="5.00"
    )
    client = Client()
    client.post(reverse("shop:basket_add", args=[book.pk]), {"quantity": 2})

    response = client.post(
        reverse("shop:checkout"),
        {"recipient": "Guest", "email": "g@example.com"},
    )

    purchase = Purchase.objects.get()
    assert response.status_code == 302
    assert response.url == reverse("shop:payment", args=[purchase.pk])
    assert purchase.lines.get().copies == 2
    warehouse.return_value.reserve.assert_called_once()
    notify.delay.assert_called_once()
    assert client.get(response.url).status_code == 200


@patch("shop.services.WarehouseClient")
def test_web_checkout_shows_warehouse_error(warehouse: MagicMock) -> None:
    """A stock problem is shown on the checkout form."""
    genre = Genre.objects.create(title="Err", slug="err")
    book = Publication.objects.create(
        category=genre, name="Err Book", writer="W", cost="5.00"
    )
    warehouse.return_value.reserve.side_effect = ValueError(
        "Insufficient stock for BOOK-1"
    )
    client = Client()
    client.post(reverse("shop:basket_add", args=[book.pk]))

    response = client.post(
        reverse("shop:checkout"),
        {"recipient": "Guest", "email": "g@example.com"},
    )

    assert response.status_code == 200
    assert "Insufficient stock" in response.content.decode()
    assert not Purchase.objects.exists()
