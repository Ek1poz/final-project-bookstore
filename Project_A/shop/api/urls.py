from rest_framework.routers import DefaultRouter

from .views import (
    BasketViewSet,
    GenreViewSet,
    PublicationViewSet,
    PurchaseViewSet,
)

router = DefaultRouter()
router.register("genres", GenreViewSet, basename="genre")
router.register("publications", PublicationViewSet, basename="publication")
router.register("purchases", PurchaseViewSet, basename="purchase")
router.register("basket", BasketViewSet, basename="basket")

urlpatterns = router.urls
