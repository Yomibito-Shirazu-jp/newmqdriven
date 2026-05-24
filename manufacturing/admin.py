from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import ManufacturingOrder

@admin.register(ManufacturingOrder)
class ManufacturingOrderAdmin(ModelAdmin):
    list_display = ('mo_number', 'product_name', 'quantity', 'due_date', 'status')
    search_fields = ('mo_number', 'product_name')
