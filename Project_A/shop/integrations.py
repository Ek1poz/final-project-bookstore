import logging
import uuid
from typing import Any

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class WarehouseUnavailable(Exception):
    """The warehouse service cannot be reached or returned a server error."""


class WarehouseClient:
    """Small client for the warehouse (Project B) reservation API."""

    def __init__(self) -> None:
        self.base_url = settings.WAREHOUSE_API_URL.rstrip("/")
        self.timeout = settings.WAREHOUSE_TIMEOUT_SECONDS

    def _post(
        self,
        path: str,
        payload: dict[str, Any],
        idempotency_key: str | None = None,
    ) -> Any:
        headers = {"X-Request-ID": str(uuid.uuid4())}
        if settings.WAREHOUSE_SERVICE_TOKEN:
            headers["X-Service-Token"] = settings.WAREHOUSE_SERVICE_TOKEN
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        # Try up to 3 times if the warehouse is not reachable.
        for attempt in range(1, 4):
            try:
                response = requests.request(
                    "POST",
                    self.base_url + path,
                    json=payload,
                    headers=headers,
                    timeout=self.timeout,
                )
                break
            except requests.RequestException as error:
                logger.warning(
                    "Warehouse attempt %s failed: POST %s (%s)",
                    attempt,
                    path,
                    error,
                )
        else:
            logger.error("Warehouse is unavailable: POST %s", path)
            raise WarehouseUnavailable("Warehouse service is unavailable")

        if response.status_code >= 500:
            logger.error(
                "Warehouse server error %s: %s",
                response.status_code,
                response.text[:300],
            )
            raise WarehouseUnavailable("Warehouse service returned an error")

        if response.status_code >= 400:
            # For example 409 "Insufficient stock for BOOK-1".
            try:
                detail = response.json().get("detail")
            except (ValueError, AttributeError):
                detail = None
            logger.warning(
                "Warehouse rejected POST %s: %s", path, response.status_code
            )
            raise ValueError(detail or "Warehouse rejected reservation")

        return response.json() if response.content else {}

    def reserve(self, reference: str, items: list[dict[str, Any]]) -> Any:
        return self._post(
            "/reservations/reserve/",
            {"reference": reference, "items": items},
            idempotency_key=reference,
        )

    def confirm(self, reference: str) -> Any:
        return self._post("/reservations/confirm/", {"reference": reference})

    def release(self, reference: str) -> Any:
        return self._post("/reservations/release/", {"reference": reference})
