from django.contrib import admin

from .models import CatalogItem, Reservation, StockRecord, Warehouse

admin.site.register(Warehouse)
admin.site.register(CatalogItem)
admin.site.register(StockRecord)
admin.site.register(Reservation)
