from typing import Any

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create warehouse operator and inventory auditor groups."

    def handle(self, *args: Any, **options: Any) -> None:
        operator, _ = Group.objects.get_or_create(name="Warehouse Operators")
        auditor, _ = Group.objects.get_or_create(name="Inventory Auditors")

        operator_permissions = Permission.objects.filter(
            codename__in=(
                "add_warehouse",
                "change_warehouse",
                "add_catalogitem",
                "change_catalogitem",
                "add_stockrecord",
                "change_stockrecord",
                "add_reservation",
                "change_reservation",
            )
        )
        auditor_permissions = Permission.objects.filter(
            codename__in=(
                "view_warehouse",
                "view_catalogitem",
                "view_stockrecord",
                "view_reservation",
            )
        )
        operator.permissions.set(operator_permissions)
        auditor.permissions.set(auditor_permissions)
        self.stdout.write(self.style.SUCCESS("Warehouse roles were seeded."))
