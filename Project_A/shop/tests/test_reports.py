import pytest
from django.core.cache import cache
from django.test import Client
from django.urls import reverse

from shop.models import Genre, Publication
from shop.tasks import generate_catalog_reports

pytestmark = pytest.mark.django_db


def test_publication_report_page(db: None) -> None:
    genre = Genre.objects.create(title="Report", slug="report")
    Publication.objects.create(
        category=genre,
        name="Low",
        writer="Author",
        cost="5.00",
        stock_hint=2,
    )
    response = Client().get(reverse("shop:publication_report"))
    assert response.status_code == 200
    assert b"Low" in response.content


def test_generate_catalog_reports_task(db: None) -> None:
    genre = Genre.objects.create(title="Analytics", slug="analytics")
    Publication.objects.create(
        category=genre,
        name="Report Book",
        writer="Author",
        cost="8.00",
        stock_hint=1,
    )
    report = generate_catalog_reports.run()
    assert len(report["low_stock"]) == 1
    assert len(report["categories"]) == 1
    assert (
        cache.get("catalog:scheduled-report")["categories"][0]["title"]
        == "Analytics"
    )


def test_clear_expired_sessions_task(db: None) -> None:
    from django.contrib.sessions.backends.db import SessionStore

    from shop.tasks import clear_expired_sessions

    session = SessionStore()
    session.create()
    session_expire = session.session_key
    from datetime import timedelta

    from django.contrib.sessions.models import Session
    from django.utils import timezone

    Session.objects.filter(session_key=session_expire).update(
        expire_date=timezone.now() - timedelta(days=1)
    )

    deleted = clear_expired_sessions.run()
    assert deleted >= 1
