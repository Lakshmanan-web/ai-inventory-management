from django.contrib import admin
from .models import Category, Product, Stock, Transaction, Alert

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'category', 'unit_price', 'current_stock', 'reorder_level', 'is_active')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'sku', 'barcode')
    ordering = ('name',)
    readonly_fields = ('current_stock', 'stock_value')

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'expiry_date', 'batch_number', 'location')
    list_filter = ('product__category', 'expiry_date', 'created_at')
    search_fields = ('product__name', 'batch_number', 'location')
    ordering = ('-created_at',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('product', 'transaction_type', 'quantity', 'unit_price', 'total_amount', 'created_by', 'created_at')
    list_filter = ('transaction_type', 'created_at', 'product__category')
    search_fields = ('product__name', 'reference_number', 'notes')
    ordering = ('-created_at',)
    readonly_fields = ('total_amount',)

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('product', 'alert_type', 'message', 'is_read', 'created_at')
    list_filter = ('alert_type', 'is_read', 'created_at')
    search_fields = ('product__name', 'message')
    ordering = ('-created_at',)
    actions = ['mark_as_read']
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "Mark selected alerts as read"
