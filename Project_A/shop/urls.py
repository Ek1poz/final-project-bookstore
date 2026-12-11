from django.urls import path

from . import views

app_name = "shop"

urlpatterns = [
    path("genres/report/", views.genre_report_async, name="genre_report"),
    path(
        "publications/report/",
        views.publication_report_async,
        name="publication_report_async",
    ),
    path(
        "publications/async/<int:pk>/",
        views.publication_detail_async,
        name="publication_detail_async",
    ),
    path(
        "reports/publications/",
        views.publication_report,
        name="publication_report",
    ),
    path("payment/<int:pk>/", views.payment_page, name="payment"),
    path(
        "payment/<int:pk>/completed/",
        views.payment_complete,
        name="payment_completed",
    ),
    path(
        "payment/<int:pk>/cancelled/",
        views.payment_cancel,
        name="payment_cancelled",
    ),
    path("", views.PublicationIndex.as_view(), name="index"),
    path("book/<int:pk>/", views.PublicationDetails.as_view(), name="detail"),
    path("book/create/", views.PublicationEditor.as_view(), name="create"),
    path(
        "book/<int:pk>/edit/", views.PublicationUpdater.as_view(), name="edit"
    ),
    path(
        "book/<int:pk>/delete/",
        views.PublicationRemover.as_view(),
        name="delete",
    ),
    path("basket/", views.basket_detail, name="basket"),
    path("basket/add/<int:pk>/", views.basket_add, name="basket_add"),
    path("basket/remove/<int:pk>/", views.basket_remove, name="basket_remove"),
    path("basket/clear/", views.basket_clear, name="basket_clear"),
    path("checkout/", views.checkout, name="checkout"),
    path("health/", views.health, name="health"),
]
