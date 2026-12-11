from rest_framework import serializers

from .models import CatalogItem, Reservation, StockRecord, Warehouse


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ("id", "code", "name", "address", "is_active")


class CatalogItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CatalogItem
        fields = ("id", "external_sku", "title", "author")


class StockSerializer(serializers.ModelSerializer):
    warehouse_code = serializers.CharField(
        source="warehouse.code", read_only=True
    )
    sku = serializers.CharField(source="item.external_sku", read_only=True)
    available = serializers.IntegerField(read_only=True)

    class Meta:
        model = StockRecord
        fields = (
            "id",
            "warehouse_code",
            "sku",
            "quantity",
            "reserved",
            "available",
        )


class ReservationItemSerializer(serializers.Serializer):
    sku = serializers.CharField(max_length=64)
    quantity = serializers.IntegerField(min_value=1)


class ReservationCreateSerializer(serializers.Serializer):
    reference = serializers.CharField(max_length=64)
    items = ReservationItemSerializer(many=True)


class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = (
            "id",
            "reference",
            "sku",
            "quantity",
            "status",
            "created_at",
            "expires_at",
        )
