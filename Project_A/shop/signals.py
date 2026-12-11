from typing import Any

from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Genre, Publication


@receiver(post_save, sender=Publication)
@receiver(post_delete, sender=Publication)
@receiver(post_save, sender=Genre)
@receiver(post_delete, sender=Genre)
def invalidate_catalog_cache(sender: type, **kwargs: Any) -> None:
    """Clear cached catalog data after catalog model changes."""
    transaction.on_commit(cache.clear)
