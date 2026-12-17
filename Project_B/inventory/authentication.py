import os

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request


class ServiceUser:
    """Project A is treated as a logged-in staff user."""

    is_authenticated = True
    is_active = True
    is_staff = True


class ServiceTokenAuthentication(BaseAuthentication):
    """Project A calls the warehouse API with the X-Service-Token header."""

    def authenticate(
        self, request: Request
    ) -> tuple[ServiceUser, None] | None:
        expected = os.getenv("WAREHOUSE_SERVICE_TOKEN")
        token = request.headers.get("X-Service-Token", "")
        if not expected or not token:
            return None  # try the next authentication class (JWT)
        if token != expected:
            raise AuthenticationFailed("Invalid service token.")
        return ServiceUser(), None
