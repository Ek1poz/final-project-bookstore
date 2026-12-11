from typing import Any

from drf_spectacular.extensions import OpenApiAuthenticationExtension


class ServiceTokenAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "inventory.authentication.ServiceTokenAuthentication"
    name = "ServiceToken"

    def get_security_definition(self, auto_schema: Any) -> dict[str, Any]:
        return {"type": "apiKey", "in": "header", "name": "X-Service-Token"}
