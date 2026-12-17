from django.db.models import QuerySet
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from inventory.analytics import inventory_snapshot
from inventory.models import Reservation, StockRecord, Warehouse
from inventory.serializers import (
    ReservationCreateSerializer,
    ReservationSerializer,
    StockSerializer,
    WarehouseSerializer,
)
from inventory.services import InsufficientStockError, ReservationService


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer
    permission_classes = (IsAuthenticated,)


class StockViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockRecord.objects.select_related(
        "warehouse", "item"
    ).order_by("id")
    serializer_class = StockSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self) -> QuerySet[StockRecord]:
        queryset = super().get_queryset()
        sku = self.request.query_params.get("sku")
        if sku:
            queryset = queryset.filter(item__external_sku=sku)
        return queryset

    @action(detail=False, methods=["get"])
    def analytics(self, request: Request) -> Response:
        return Response(inventory_snapshot())


class ReservationViewSet(viewsets.GenericViewSet):
    """Reserve, confirm and release books for orders."""

    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    permission_classes = (IsAuthenticated,)

    @action(detail=False, methods=["post"])
    def reserve(self, request: Request) -> Response:
        serializer = ReservationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reference = serializer.validated_data["reference"]
        try:
            reservations = ReservationService.reserve(
                reference, serializer.validated_data["items"]
            )
        except InsufficientStockError as error:
            return Response(
                {"detail": str(error)}, status=status.HTTP_409_CONFLICT
            )
        return Response(
            ReservationSerializer(reservations, many=True).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"])
    def confirm(self, request: Request) -> Response:
        reference = request.data.get("reference")
        if not reference:
            return Response(
                {"reference": "This field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reservations = ReservationService.confirm(reference)
        return Response(ReservationSerializer(reservations, many=True).data)

    @action(detail=False, methods=["post"])
    def release(self, request: Request) -> Response:
        reference = request.data.get("reference")
        if not reference:
            return Response(
                {"reference": "This field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reservations = ReservationService.release(reference)
        return Response(ReservationSerializer(reservations, many=True).data)
