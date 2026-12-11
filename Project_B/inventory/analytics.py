from typing import Any

from django.db.models import Count, Sum

from .models import Reservation, StockRecord, Warehouse


def inventory_snapshot() -> dict[str, Any]:
    """Return aggregated warehouse, reservation and low-stock data."""
    warehouses = Warehouse.objects.annotate(
        total_quantity=Sum("stock__quantity"),
        total_reserved=Sum("stock__reserved"),
    ).values("code", "name", "total_quantity", "total_reserved")
    reservations = Reservation.objects.values("status").annotate(
        count=Count("id")
    )
    low_stock = StockRecord.objects.filter(quantity__lte=5).count()
    return {
        "warehouses": list(warehouses),
        "reservations": list(reservations),
        "low_stock_records": low_stock,
    }
