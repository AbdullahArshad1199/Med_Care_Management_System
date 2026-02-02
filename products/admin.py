from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']
    list_filter = ['created_at']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'company', 'quantity', 'sale_price', 'expiry_date', 'is_expired', 'is_low_stock']
    list_filter = ['category', 'expiry_date', 'created_at']
    search_fields = ['name', 'company', 'batch_number']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'category', 'company')
        }),
        ('Pricing', {
            'fields': ('purchase_price', 'sale_price')
        }),
        ('Stock Information', {
            'fields': ('quantity', 'low_stock_threshold', 'batch_number', 'expiry_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
