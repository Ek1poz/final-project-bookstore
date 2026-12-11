from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Genre(models.Model):
    title = models.CharField(_("title"), max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ("title",)
        verbose_name = _("genre")
        verbose_name_plural = _("genres")

    def __str__(self) -> str:
        return self.title


class Publication(models.Model):
    """A book in the catalog."""

    category = models.ForeignKey(
        Genre,
        related_name="publications",
        on_delete=models.CASCADE,
        verbose_name=_("genre"),
    )
    name = models.CharField(_("title"), max_length=150)
    writer = models.CharField(_("author"), max_length=150)
    cost = models.DecimalField(_("price"), max_digits=8, decimal_places=2)
    synopsis = models.TextField(_("description"), blank=True)
    stock_hint = models.PositiveIntegerField(_("stock"), default=0)

    class Meta:
        ordering = ("name",)
        verbose_name = _("book")
        verbose_name_plural = _("books")

    def __str__(self) -> str:
        return f"{self.name} — {self.writer}"


class Purchase(models.Model):
    """An order. Its books are reserved in the warehouse (Project B)."""

    class State(models.TextChoices):
        PENDING = "pending", _("Pending")
        RESERVED = "reserved", _("Reserved")
        PAID = "paid", _("Paid")
        CANCELLED = "cancelled", _("Cancelled")

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name=_("customer"),
    )
    recipient = models.CharField(_("recipient"), max_length=120)
    email = models.EmailField(_("email"))
    state = models.CharField(
        _("state"), max_length=16, choices=State.choices, default=State.PENDING
    )
    reference = models.CharField(_("reference"), max_length=64, unique=True)
    payment_reference = models.CharField(
        _("payment reference"), max_length=255, blank=True
    )
    created = models.DateTimeField(_("created"), auto_now_add=True)

    class Meta:
        ordering = ("-created",)
        verbose_name = _("purchase")
        verbose_name_plural = _("purchases")

    def __str__(self) -> str:
        return self.reference

    def total(self) -> Decimal:
        return sum((line.total for line in self.lines.all()), Decimal("0"))


class PurchaseLine(models.Model):
    purchase = models.ForeignKey(
        Purchase, related_name="lines", on_delete=models.CASCADE
    )
    publication = models.ForeignKey(
        Publication, on_delete=models.PROTECT, verbose_name=_("book")
    )
    unit_price = models.DecimalField(
        _("price"), max_digits=8, decimal_places=2
    )
    copies = models.PositiveIntegerField(_("quantity"), default=1)

    @property
    def total(self) -> Decimal:
        return self.unit_price * self.copies
