from rest_framework.routers import DefaultRouter

from .views import ReservationViewSet, StockViewSet, WarehouseViewSet

router = DefaultRouter()
router.register("warehouses", WarehouseViewSet, basename="warehouse")
router.register("stock", StockViewSet, basename="stock")
router.register("reservations", ReservationViewSet, basename="reservation")

urlpatterns = router.urls
