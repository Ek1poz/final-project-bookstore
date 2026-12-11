import django_filters

from shop.models import Publication


class PublicationFilter(django_filters.FilterSet):
    """Filter books by genre, author and price.

    Example: /api/publications/?min_price=10&max_price=50
    """

    min_price = django_filters.NumberFilter(
        field_name="cost", lookup_expr="gte"
    )
    max_price = django_filters.NumberFilter(
        field_name="cost", lookup_expr="lte"
    )
    writer = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Publication
        fields = ("category", "writer", "min_price", "max_price")
