from django.db import models


class Warehouse(models.Model):
    code = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class CatalogItem(models.Model):
    external_sku = models.CharField(max_length=64, unique=True)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200, blank=True)

    def __str__(self) -> str:
        return self.title


class StockRecord(models.Model):
    warehouse = models.ForeignKey(
        Warehouse, related_name="stock", on_delete=models.CASCADE
    )
    item = models.ForeignKey(
        CatalogItem, related_name="stock", on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(default=0)
    reserved = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("warehouse", "item")

    @property
    def available(self) -> int:
        return max(0, self.quantity - self.reserved)


class Reservation(models.Model):
    """Represent a temporary or confirmed stock reservation."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        CONFIRMED = "confirmed", "Confirmed"
        RELEASED = "released", "Released"

    reference = models.CharField(max_length=64)
    sku = models.CharField(max_length=64)
    quantity = models.PositiveIntegerField()
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.ACTIVE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        # One order (reference) can reserve several different books.
        unique_together = ("reference", "sku")
