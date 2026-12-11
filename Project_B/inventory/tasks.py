from celery import shared_task
from django.utils import timezone

from .models import Reservation
from .services import ReservationService


@shared_task
def expire_reservations() -> int:
    """Release reservations that were not paid in time."""
    references = set(
        Reservation.objects.filter(
            status=Reservation.Status.ACTIVE, expires_at__lt=timezone.now()
        ).values_list("reference", flat=True)
    )
    for reference in references:
        ReservationService.release(reference)
    return len(references)
