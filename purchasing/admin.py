from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import PurchaseOrder

@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(ModelAdmin):
    list_display = ('order_number', 'supplier_name', 'order_date', 'total_amount', 'status')
    search_fields = ('order_number', 'supplier_name')
