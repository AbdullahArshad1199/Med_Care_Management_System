from django.contrib import admin
from .models import Sale, SaleItem


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    readonly_fields = ['total']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'customer_name', 'cashier', 'payment_method', 'grand_total', 'created_at']
    list_filter = ['payment_method', 'created_at']
    search_fields = ['invoice_number', 'customer_name']
    readonly_fields = ['subtotal', 'grand_total', 'created_at']
    inlines = [SaleItemInline]
    date_hierarchy = 'created_at'


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ['sale', 'product', 'quantity', 'unit_price', 'total']
    list_filter = ['sale__created_at']
    search_fields = ['product__name', 'sale__invoice_number']
