from rest_framework import serializers

from shop.models import Genre, Publication, Purchase, PurchaseLine


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ("id", "title", "slug")


class PublicationSerializer(serializers.ModelSerializer):
    category = GenreSerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        source="category", queryset=Genre.objects.all(), write_only=True
    )

    class Meta:
        model = Publication
        fields = (
            "id",
            "category",
            "category_id",
            "name",
            "writer",
            "cost",
            "synopsis",
            "stock_hint",
        )


class PurchaseLineSerializer(serializers.ModelSerializer):
    total = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )

    class Meta:
        model = PurchaseLine
        fields = ("id", "publication", "unit_price", "copies", "total")
        read_only_fields = (
            "id",
            "publication",
            "unit_price",
            "copies",
            "total",
        )


class PurchaseSerializer(serializers.ModelSerializer):
    lines = PurchaseLineSerializer(many=True, read_only=True)

    class Meta:
        model = Purchase
        fields = (
            "id",
            "recipient",
            "email",
            "state",
            "reference",
            "payment_reference",
            "created",
            "lines",
        )
        read_only_fields = (
            "id",
            "state",
            "reference",
            "payment_reference",
            "created",
            "lines",
        )


class PurchaseItemInputSerializer(serializers.Serializer):
    publication = serializers.PrimaryKeyRelatedField(
        queryset=Publication.objects.all()
    )
    copies = serializers.IntegerField(min_value=1, max_value=100)


class PurchaseCreateSerializer(serializers.Serializer):
    recipient = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    items = PurchaseItemInputSerializer(many=True, allow_empty=False)


class BasketRowSerializer(serializers.Serializer):
    publication = PublicationSerializer(read_only=True)
    quantity = serializers.IntegerField(min_value=1)
    price = serializers.DecimalField(max_digits=8, decimal_places=2)
    total = serializers.DecimalField(max_digits=12, decimal_places=2)


class BasketSerializer(serializers.Serializer):
    items = BasketRowSerializer(many=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2)


class BasketAddSerializer(serializers.Serializer):
    publication_id = serializers.PrimaryKeyRelatedField(
        source="publication", queryset=Publication.objects.all()
    )
    quantity = serializers.IntegerField(min_value=1, default=1)
    replace = serializers.BooleanField(default=False)
