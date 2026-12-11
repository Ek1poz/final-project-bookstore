import logging

from asgiref.sync import sync_to_async
from django.conf import settings
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.core.cache import cache
from django.db.models import Count, F, Q, QuerySet
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .basket import Basket
from .forms import CheckoutForm
from .integrations import WarehouseClient, WarehouseUnavailable
from .models import Genre, Publication, Purchase
from .services import create_purchase
from .tasks import notify_order

logger = logging.getLogger(__name__)


async def genre_report_async(request: HttpRequest) -> HttpResponse:
    """Render the genre publication count report asynchronously."""
    genres = [
        genre
        async for genre in Genre.objects.annotate(
            publications_count=Count("publications")
        ).aiterator()
    ]
    return await sync_to_async(render)(
        request,
        "shop/genre_report.html",
        {"genres": genres},
    )


async def publication_report_async(request: HttpRequest) -> HttpResponse:
    """Render the low-stock and high-price report asynchronously."""
    queryset = (
        Publication.objects.annotate(
            total_stock_value=F("cost") * F("stock_hint")
        )
        .filter(Q(stock_hint__lt=5) | Q(cost__gt=1000))
        .select_related("category")
    )
    publications = [publication async for publication in queryset.aiterator()]
    return await sync_to_async(render)(
        request,
        "shop/publication_report.html",
        {"publications": publications},
    )


async def publication_detail_async(
    request: HttpRequest, pk: int
) -> HttpResponse:
    """Render one publication using an asynchronous database lookup."""
    cache_key = f"publication-detail:{pk}"
    publication = await cache.aget(cache_key)
    if publication is None:
        try:
            publication = await Publication.objects.select_related(
                "category"
            ).aget(pk=pk)
        except Publication.DoesNotExist as error:
            raise Http404("Publication not found.") from error
        await cache.aset(cache_key, publication, timeout=60 * 15)
    return await sync_to_async(render)(
        request,
        "shop/detail_async.html",
        {"publication": publication},
    )


class PublicationIndex(ListView):
    model = Publication
    template_name = "shop/index.html"
    context_object_name = "publications"
    paginate_by = 12

    def get_queryset(self) -> QuerySet[Publication]:
        queryset = Publication.objects.select_related("category")
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(name__icontains=query)
        return queryset


class PublicationDetails(DetailView):
    model = Publication
    template_name = "shop/detail.html"
    context_object_name = "publication"

    def get_object(
        self, queryset: QuerySet[Publication] | None = None
    ) -> Publication:
        key = f"publication:{self.kwargs['pk']}"
        cached = cache.get(key)
        if cached:
            return cached
        publication = super().get_object(queryset)
        cache.set(key, publication, timeout=300)
        return publication


class CatalogManagerMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Common settings for the views that change the catalog."""

    model = Publication
    fields = ("category", "name", "writer", "cost", "synopsis", "stock_hint")
    template_name = "shop/editor.html"
    success_url = reverse_lazy("shop:index")


class PublicationEditor(CatalogManagerMixin, CreateView):
    permission_required = "shop.add_publication"


class PublicationUpdater(CatalogManagerMixin, UpdateView):
    permission_required = "shop.change_publication"


class PublicationRemover(CatalogManagerMixin, DeleteView):
    permission_required = "shop.delete_publication"
    template_name = "shop/confirm_delete.html"


def basket_detail(request: HttpRequest) -> HttpResponse:
    return render(request, "shop/basket.html", {"basket": Basket(request)})


def basket_add(request: HttpRequest, pk: int) -> HttpResponse:
    publication = get_object_or_404(Publication, pk=pk)
    Basket(request).add(
        publication, quantity=int(request.POST.get("quantity", 1))
    )
    return redirect("shop:basket")


def basket_remove(request: HttpRequest, pk: int) -> HttpResponse:
    publication = get_object_or_404(Publication, pk=pk)
    Basket(request).remove(publication)
    return redirect("shop:basket")


def basket_clear(request: HttpRequest) -> HttpResponse:
    Basket(request).clear()
    return redirect("shop:basket")


def get_own_purchase(request: HttpRequest, pk: int) -> Purchase:
    """Return the purchase only if it belongs to the current visitor."""
    purchase = get_object_or_404(Purchase, pk=pk)
    user = request.user
    if user.is_authenticated and (
        user.is_staff or purchase.customer_id == user.pk
    ):
        return purchase
    # Guests can see the purchases they created in this browser session.
    if pk in request.session.get("purchase_ids", []):
        return purchase
    raise Http404("Purchase not found.")


def mark_paid(purchase: Purchase, payment_reference: str) -> None:
    """Mark the purchase paid and confirm the warehouse reservation."""
    purchase.state = Purchase.State.PAID
    purchase.payment_reference = payment_reference
    purchase.save(update_fields=["state", "payment_reference"])
    try:
        WarehouseClient().confirm(purchase.reference)
    except (WarehouseUnavailable, ValueError):
        logger.exception(
            "Could not confirm reservation %s", purchase.reference
        )


def checkout(request: HttpRequest) -> HttpResponse:
    """Create a purchase from the basket and reserve the books."""
    basket = Basket(request)
    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        items = [(row["publication"], row["quantity"]) for row in basket]
        if not items:
            form.add_error(None, "The basket is empty.")
        else:
            try:
                purchase = create_purchase(
                    request.user,
                    form.cleaned_data["recipient"],
                    form.cleaned_data["email"],
                    items,
                )
            except (WarehouseUnavailable, ValueError) as error:
                form.add_error(None, str(error))
            else:
                basket.clear()
                request.session["purchase_ids"] = request.session.get(
                    "purchase_ids", []
                ) + [purchase.pk]
                notify_order.delay(purchase.email, purchase.reference)
                return redirect("shop:payment", pk=purchase.pk)
    return render(
        request, "shop/checkout.html", {"form": form, "basket": basket}
    )


def health(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"status": "ok"})


def publication_report(request: HttpRequest) -> HttpResponse:
    """Render cached low-stock publication data."""
    key = "catalog:publication-report"
    publications = cache.get(key)
    if publications is None:
        publications = list(
            Publication.objects.filter(stock_hint__lt=5).values(
                "id", "name", "writer", "cost", "stock_hint"
            )[:100]
        )
        cache.set(key, publications, timeout=300)
    return render(request, "shop/report.html", {"publications": publications})


def payment_page(request: HttpRequest, pk: int) -> HttpResponse:
    """Show the payment page. POST starts the payment."""
    purchase = get_own_purchase(request, pk)
    if purchase.state == Purchase.State.PAID:
        return render(request, "shop/accepted.html", {"purchase": purchase})
    if purchase.state == Purchase.State.CANCELLED:
        return render(
            request, "shop/payment_cancelled.html", {"purchase": purchase}
        )
    if request.method != "POST":
        return render(request, "shop/payment.html", {"purchase": purchase})

    if not settings.STRIPE_SECRET_KEY:
        # Demo mode without Stripe: pressing the button pays the purchase.
        mark_paid(purchase, "demo-payment")
        return render(request, "shop/accepted.html", {"purchase": purchase})

    import stripe

    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": f"Purchase {purchase.reference}"
                        },
                        "unit_amount": int(purchase.total() * 100),
                    },
                    "quantity": 1,
                }
            ],
            success_url=request.build_absolute_uri(
                reverse("shop:payment_completed", args=[purchase.pk])
            )
            + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=request.build_absolute_uri(
                reverse("shop:payment_cancelled", args=[purchase.pk])
            ),
        )
    except stripe.StripeError:
        logger.exception(
            "Stripe session was not created for purchase %s",
            purchase.reference,
        )
        return HttpResponse("Payment provider unavailable.", status=502)
    purchase.payment_reference = session.id
    purchase.save(update_fields=["payment_reference"])
    return redirect(session.url)


def payment_complete(request: HttpRequest, pk: int) -> HttpResponse:
    """Stripe returns here after payment; check that it is really paid."""
    purchase = get_own_purchase(request, pk)
    session_id = request.GET.get("session_id", "")
    if (
        purchase.state != Purchase.State.RESERVED
        or not settings.STRIPE_SECRET_KEY
    ):
        return redirect("shop:payment", pk=purchase.pk)
    if not session_id or session_id != purchase.payment_reference:
        return HttpResponse("Unknown payment session.", status=400)

    import stripe

    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        session = stripe.checkout.Session.retrieve(session_id)
    except stripe.StripeError:
        logger.exception(
            "Could not check Stripe session for purchase %s",
            purchase.reference,
        )
        return HttpResponse("Payment provider unavailable.", status=502)
    if session.payment_status != "paid":
        return redirect("shop:payment", pk=purchase.pk)

    mark_paid(purchase, session_id)
    return render(request, "shop/accepted.html", {"purchase": purchase})


def payment_cancel(request: HttpRequest, pk: int) -> HttpResponse:
    """Cancel an unpaid purchase and give the books back to the warehouse."""
    purchase = get_own_purchase(request, pk)
    if purchase.state == Purchase.State.PAID:
        return render(request, "shop/accepted.html", {"purchase": purchase})
    purchase.state = Purchase.State.CANCELLED
    purchase.save(update_fields=["state"])
    try:
        WarehouseClient().release(purchase.reference)
    except (WarehouseUnavailable, ValueError):
        logger.exception(
            "Could not release reservation %s", purchase.reference
        )
    return render(
        request, "shop/payment_cancelled.html", {"purchase": purchase}
    )
