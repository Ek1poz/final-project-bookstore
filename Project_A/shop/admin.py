from django.contrib import admin

from .models import Genre, Publication, Purchase, PurchaseLine


class PublicationInline(admin.TabularInline):
    model = Publication
    extra = 1


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("title", "slug")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [PublicationInline]


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ("name", "writer", "cost", "stock_hint", "category")
    list_filter = ("category", "writer")
    search_fields = ("name", "writer")


class PurchaseLineInline(admin.TabularInline):
    model = PurchaseLine
    raw_id_fields = ("publication",)
    extra = 0


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ("reference", "recipient", "email", "state", "created")
    list_filter = ("state", "created")
    search_fields = ("reference", "recipient", "email")
    inlines = [PurchaseLineInline]
