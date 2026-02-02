from django.contrib import admin
from .models import Purchase, PurchaseItem


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 0
    readonly_fields = ['total']


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'supplier', 'purchased_by', 'grand_total', 'created_at']
    list_filter = ['created_at']
    search_fields = ['invoice_number', 'supplier__name']
    readonly_fields = ['subtotal', 'grand_total', 'created_at']
    inlines = [PurchaseItemInline]
    date_hierarchy = 'created_at'


@admin.register(PurchaseItem)
class PurchaseItemAdmin(admin.ModelAdmin):
    list_display = ['purchase', 'product', 'quantity', 'unit_price', 'total', 'expiry_date']
    list_filter = ['purchase__created_at']
    search_fields = ['product__name', 'purchase__invoice_number']
