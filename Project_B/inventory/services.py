import logging
from datetime import timedelta
from typing import Any

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import CatalogItem, Reservation, StockRecord

logger = logging.getLogger(__name__)


class InsufficientStockError(Exception):
    """Not enough books in stock or the book is unknown."""


class ReservationService:
    """Reserve, confirm and release books in the warehouse."""

    @staticmethod
    @transaction.atomic
    def reserve(
        reference: str, items: list[dict[str, Any]]
    ) -> list[Reservation]:
        """Reserve books for an order (already reserved books are skipped)."""
        reservations = []
        for item in items:
            sku = item["sku"]
            quantity = item["quantity"]
            if Reservation.objects.filter(
                reference=reference, sku=sku
            ).exists():
                continue

            catalog_item = CatalogItem.objects.filter(external_sku=sku).first()
            if catalog_item is None:
                raise InsufficientStockError(f"Unknown SKU: {sku}")

            record = (
                StockRecord.objects.select_for_update()
                .filter(item=catalog_item)
                .order_by("-quantity")
                .first()
            )
            if record is None or record.available < quantity:
                raise InsufficientStockError(f"Insufficient stock for {sku}")

            record.reserved = F("reserved") + quantity
            record.save(update_fields=["reserved"])
            reservation = Reservation.objects.create(
                reference=reference,
                sku=sku,
                quantity=quantity,
                expires_at=timezone.now() + timedelta(minutes=30),
            )
            reservations.append(reservation)
        return reservations

    @staticmethod
    @transaction.atomic
    def release(reference: str) -> list[Reservation]:
        """Release all active reservations with a reference."""
        released = []
        for reservation in Reservation.objects.select_for_update().filter(
            reference=reference, status=Reservation.Status.ACTIVE
        ):
            record = (
                StockRecord.objects.select_for_update()
                .filter(item__external_sku=reservation.sku)
                .first()
            )
            if record:
                record.reserved = max(
                    0, record.reserved - reservation.quantity
                )
                record.save(update_fields=["reserved"])
            reservation.status = Reservation.Status.RELEASED
            reservation.save(update_fields=["status"])
            released.append(reservation)
        return released

    @staticmethod
    @transaction.atomic
    def confirm(reference: str) -> list[Reservation]:
        """Confirm active reservations and deduct stock."""
        confirmed = []
        for reservation in Reservation.objects.select_for_update().filter(
            reference=reference, status=Reservation.Status.ACTIVE
        ):
            record = (
                StockRecord.objects.select_for_update()
                .filter(item__external_sku=reservation.sku)
                .first()
            )
            if record:
                record.quantity = max(
                    0, record.quantity - reservation.quantity
                )
                record.reserved = max(
                    0, record.reserved - reservation.quantity
                )
                record.save(update_fields=["quantity", "reserved"])
            reservation.status = Reservation.Status.CONFIRMED
            reservation.save(update_fields=["status"])
            confirmed.append(reservation)
        return confirmed
