from typing import Any

from celery import shared_task
from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.core.mail import send_mail
from django.db.models import Count
from django.utils import timezone

from .models import Genre, Publication


@shared_task
def notify_order(recipient: str, reference: str) -> None:
    """Send an order confirmation email."""
    send_mail(
        "Order received",
        f"Your purchase reference is {reference}.",
        settings.DEFAULT_FROM_EMAIL,
        [recipient],
    )


@shared_task
def generate_catalog_reports() -> dict[str, list[dict[str, Any]]]:
    """Build a daily catalog report and keep it in the cache."""
    low_stock = list(
        Publication.objects.filter(stock_hint__lt=5).values(
            "id", "name", "writer", "cost", "stock_hint"
        )[:100]
    )
    categories = list(
        Genre.objects.annotate(publication_count=Count("publications")).values(
            "id", "title", "publication_count"
        )
    )
    report = {"low_stock": low_stock, "categories": categories}
    cache.set("catalog:scheduled-report", report, timeout=86400)
    return report


@shared_task
def clear_expired_sessions() -> int:
    """Delete expired Django sessions."""
    deleted, _ = Session.objects.filter(
        expire_date__lt=timezone.now()
    ).delete()
    return deleted
