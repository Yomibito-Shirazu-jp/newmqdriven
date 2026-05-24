from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import InventoryItem

@admin.register(InventoryItem)
class InventoryItemAdmin(ModelAdmin):
    list_display = ('item_code', 'name', 'quantity', 'location')
    search_fields = ('item_code', 'name')
