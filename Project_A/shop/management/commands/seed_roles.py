from typing import Any

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create bookstore reader and catalog manager groups."

    def handle(self, *args: Any, **options: Any) -> None:
        manager, _ = Group.objects.get_or_create(name="Catalog Managers")
        reader, _ = Group.objects.get_or_create(name="Readers")

        manager.permissions.set(
            Permission.objects.filter(
                codename__in=(
                    "add_publication",
                    "change_publication",
                    "delete_publication",
                    "add_genre",
                    "change_genre",
                    "delete_genre",
                    "view_purchase",
                    "change_purchase",
                )
            )
        )
        reader.permissions.set(
            Permission.objects.filter(
                codename__in=(
                    "view_publication",
                    "view_genre",
                    "add_purchase",
                    "view_purchase",
                )
            )
        )
        self.stdout.write(self.style.SUCCESS("Bookstore roles were seeded."))
