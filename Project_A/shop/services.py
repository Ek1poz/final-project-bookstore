import logging
import uuid

from django.contrib.auth.models import AnonymousUser
from django.db import transaction

from members.models import Reader

from .integrations import WarehouseClient, WarehouseUnavailable
from .models import Publication, Purchase, PurchaseLine

logger = logging.getLogger(__name__)


def create_purchase(
    customer: Reader | AnonymousUser | None,
    recipient: str,
    email: str,
    items: list[tuple[Publication, int]],
) -> Purchase:
    """Reserve stock in the warehouse and save the purchase.

    items is a list of (publication, copies) pairs.
    Raises WarehouseUnavailable or ValueError (not enough stock).
    """
    reference = f"ORD-{uuid.uuid4().hex[:12].upper()}"
    client = WarehouseClient()
    client.reserve(
        reference,
        [
            {"sku": f"BOOK-{publication.pk}", "quantity": copies}
            for publication, copies in items
        ],
    )

    try:
        with transaction.atomic():
            purchase = Purchase.objects.create(
                customer=(
                    customer
                    if customer and customer.is_authenticated
                    else None
                ),
                recipient=recipient,
                email=email,
                reference=reference,
                state=Purchase.State.RESERVED,
            )
            PurchaseLine.objects.bulk_create(
                [
                    PurchaseLine(
                        purchase=purchase,
                        publication=publication,
                        unit_price=publication.cost,
                        copies=copies,
                    )
                    for publication, copies in items
                ]
            )
    except Exception:
        # The purchase was not saved, so give the reserved books back.
        logger.exception(
            "Purchase %s was not saved, releasing reservation", reference
        )
        try:
            client.release(reference)
        except (WarehouseUnavailable, ValueError):
            logger.exception("Could not release reservation %s", reference)
        raise
    return purchase
