from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Reader


@admin.register(Reader)
class ReaderAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Additional information",
            {"fields": ("phone", "preferred_language")},
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Additional information",
            {"fields": ("phone", "preferred_language")},
        ),
    )
