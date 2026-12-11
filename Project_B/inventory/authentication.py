import hmac
import os
from types import SimpleNamespace

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request


class ServiceTokenAuthentication(BaseAuthentication):
    """Project A calls the warehouse API with the X-Service-Token header."""

    def authenticate(
        self, request: Request
    ) -> tuple[SimpleNamespace, None] | None:
        expected = os.getenv("WAREHOUSE_SERVICE_TOKEN")
        token = request.headers.get("X-Service-Token", "")
        if not expected or not token:
            return None  # try the next authentication class (JWT)
        if not hmac.compare_digest(token, expected):
            raise AuthenticationFailed("Invalid service token.")
        service_user = SimpleNamespace(
            is_authenticated=True, is_active=True, is_staff=True
        )
        return service_user, None
