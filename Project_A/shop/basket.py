from collections.abc import Iterator
from decimal import Decimal
from typing import Any

from django.http import HttpRequest

from .models import Publication


class Basket:
    """Manage publication items stored in the request session."""

    session_key = "reader-basket"

    def __init__(self, request: HttpRequest) -> None:
        self.session = request.session
        self.items = self.session.get(self.session_key, {})

    def add(
        self,
        publication: Publication,
        quantity: int = 1,
        replace: bool = False,
    ) -> None:
        key = str(publication.pk)
        current = self.items.setdefault(
            key, {"quantity": 0, "price": str(publication.cost)}
        )
        current["quantity"] = (
            quantity if replace else current["quantity"] + quantity
        )
        self.save()

    def remove(self, publication: Publication) -> None:
        self.items.pop(str(publication.pk), None)
        self.save()

    def clear(self) -> None:
        self.session.pop(self.session_key, None)
        if hasattr(self.session, "modified"):
            self.session.modified = True

    def save(self) -> None:
        self.session[self.session_key] = self.items
        if hasattr(self.session, "modified"):
            self.session.modified = True

    def __iter__(self) -> Iterator[dict[str, Any]]:
        publications = Publication.objects.in_bulk(self.items)
        for pk, values in self.items.items():
            publication = publications.get(int(pk))
            if publication:
                yield {
                    "publication": publication,
                    "quantity": values["quantity"],
                    "price": Decimal(values["price"]),
                    "total": Decimal(values["price"]) * values["quantity"],
                }

    @property
    def total(self) -> Decimal:
        return sum((row["total"] for row in self), Decimal("0"))
