from django.apps import AppConfig


class InventoryConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "inventory"

    def ready(self) -> None:
        """Register the OpenAPI extension for service-token authentication."""
        from . import openapi_extensions  # noqa: F401
