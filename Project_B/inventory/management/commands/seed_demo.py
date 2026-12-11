from typing import Any

from django.core.management.base import BaseCommand

from inventory.models import CatalogItem, StockRecord, Warehouse


class Command(BaseCommand):
    help = "Seed demo warehouse inventory."

    def handle(self, *args: Any, **options: Any) -> None:
        central, _ = Warehouse.objects.get_or_create(
            code="CENTRAL",
            defaults={"name": "Central Warehouse", "address": "Kyiv"},
        )
        for sku, title, quantity in (
            ("BOOK-1", "Distributed Systems", 20),
            ("BOOK-2", "Django in Practice", 8),
            ("BOOK-3", "The Ukrainian Library", 3),
        ):
            item, _ = CatalogItem.objects.get_or_create(
                external_sku=sku,
                defaults={"title": title, "author": "Demo Author"},
            )
            StockRecord.objects.update_or_create(
                warehouse=central,
                item=item,
                defaults={"quantity": quantity},
            )
        self.stdout.write(
            self.style.SUCCESS("Seeded demo warehouse inventory.")
        )
