from decimal import Decimal
from typing import Any

from django.core.management.base import BaseCommand

from shop.models import Genre, Publication


class Command(BaseCommand):
    help = "Seed demo genres and publications."

    def handle(self, *args: Any, **options: Any) -> None:
        science, _ = Genre.objects.get_or_create(
            title="Science", defaults={"slug": "science"}
        )
        fiction, _ = Genre.objects.get_or_create(
            title="Fiction", defaults={"slug": "fiction"}
        )
        rows = (
            ("Distributed Systems", "M. Architect", "48.00", science, 12),
            ("Django in Practice", "L. Developer", "32.50", science, 3),
            ("The Ukrainian Library", "A. Writer", "18.00", fiction, 1),
        )
        created = 0
        for name, writer, cost, genre, stock_hint in rows:
            _, was_created = Publication.objects.get_or_create(
                name=name,
                defaults={
                    "category": genre,
                    "writer": writer,
                    "cost": Decimal(cost),
                    "synopsis": f"Demo publication: {name}",
                    "stock_hint": stock_hint,
                },
            )
            created += was_created
        self.stdout.write(
            self.style.SUCCESS(f"Seeded {created} demo publications.")
        )
