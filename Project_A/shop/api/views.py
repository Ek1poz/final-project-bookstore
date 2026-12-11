from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import (
    AllowAny,
    BasePermission,
    IsAdminUser,
    IsAuthenticated,
)
from rest_framework.request import Request
from rest_framework.response import Response

from shop.basket import Basket
from shop.integrations import WarehouseUnavailable
from shop.models import Genre, Publication, Purchase
from shop.services import create_purchase

from .filters import PublicationFilter
from .serializers import (
    BasketAddSerializer,
    BasketSerializer,
    GenreSerializer,
    PublicationSerializer,
    PurchaseCreateSerializer,
    PurchaseSerializer,
)


class PublicCatalogMixin:
    """Use public read permissions and admin-only write permissions."""

    def get_permissions(self) -> list[BasePermission]:
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsAdminUser()]


class GenreViewSet(PublicCatalogMixin, viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer


class PublicationViewSet(PublicCatalogMixin, viewsets.ModelViewSet):
    queryset = Publication.objects.select_related("category").all()
    serializer_class = PublicationSerializer
    filterset_class = PublicationFilter
    search_fields = ("name", "writer", "synopsis")
    ordering_fields = ("name", "cost")


class PurchaseViewSet(viewsets.ModelViewSet):
    """Readers create and view their own purchases."""

    serializer_class = PurchaseSerializer
    permission_classes = (IsAuthenticated,)
    http_method_names = ("get", "post", "options")

    def get_queryset(self) -> QuerySet[Purchase]:
        if getattr(self, "swagger_fake_view", False):
            return Purchase.objects.none()
        queryset = Purchase.objects.prefetch_related("lines")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(customer=self.request.user)

    @extend_schema(
        request=PurchaseCreateSerializer, responses={201: PurchaseSerializer}
    )
    def create(self, request: Request) -> Response:
        serializer = PurchaseCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        items = [
            (item["publication"], item["copies"]) for item in data["items"]
        ]
        try:
            purchase = create_purchase(
                request.user, data["recipient"], data["email"], items
            )
        except WarehouseUnavailable as error:
            return Response(
                {"detail": str(error)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except ValueError as error:
            return Response(
                {"detail": str(error)}, status=status.HTTP_409_CONFLICT
            )
        return Response(
            PurchaseSerializer(purchase).data, status=status.HTTP_201_CREATED
        )


class BasketViewSet(viewsets.ViewSet):
    """Manage the session basket through REST actions."""

    permission_classes = (AllowAny,)
    serializer_class = BasketSerializer

    def list(self, request: Request) -> Response:
        basket = Basket(request)
        rows = list(basket)
        payload = {"items": rows, "total": basket.total}
        return Response(BasketSerializer(payload).data)

    @action(detail=False, methods=["post"])
    def add(self, request: Request) -> Response:
        serializer = BasketAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        Basket(request).add(
            data["publication"],
            quantity=data["quantity"],
            replace=data["replace"],
        )
        return self.list(request)

    @action(detail=False, methods=["post"])
    def remove(self, request: Request) -> Response:
        publication_id = request.data.get("publication_id")
        publication = Publication.objects.filter(pk=publication_id).first()
        if publication is None:
            return Response({"detail": "Publication not found."}, status=404)
        Basket(request).remove(publication)
        return self.list(request)

    @action(detail=False, methods=["post", "delete"])
    def clear(self, request: Request) -> Response:
        Basket(request).clear()
        return Response(status=status.HTTP_204_NO_CONTENT)
