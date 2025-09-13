from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    # Dashboard and overview
    path('', views.inventory_dashboard, name='dashboard'),
    
    # Product management
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_add, name='product_add'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('products/import-excel/', views.product_import_excel, name='product_import_excel'),
    path('products/import-confirm/', views.product_import_confirm, name='product_import_confirm'),
    path('products/download-template/', views.product_download_template, name='product_download_template'),
    path('products/export-excel/', views.product_export_excel, name='product_export_excel'),
    
    # Category management
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.category_add, name='category_add'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    
    # Stock management
    path('stock/', views.stock_list, name='stock_list'),
    path('stock/add/', views.stock_add, name='stock_add'),
    path('stock/<int:pk>/edit/', views.stock_edit, name='stock_edit'),
    path('stock/<int:pk>/delete/', views.stock_delete, name='stock_delete'),
    
    # Transaction management
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('transactions/add/', views.transaction_add, name='transaction_add'),
    path('transactions/<int:pk>/', views.transaction_detail, name='transaction_detail'),
    path('transactions/<int:pk>/edit/', views.transaction_edit, name='transaction_edit'),
    path('transactions/<int:pk>/delete/', views.transaction_delete, name='transaction_delete'),
    
    # Alert management
    path('alerts/', views.alert_list, name='alert_list'),
    path('alerts/<int:pk>/mark-read/', views.alert_mark_read, name='alert_mark_read'),
    path('alerts/mark-all-read/', views.alert_mark_all_read, name='alert_mark_all_read'),
    
    # Reports
    path('reports/', views.report_list, name='report_list'),
    path('reports/inventory-summary/', views.inventory_summary_report, name='inventory_summary_report'),
    path('reports/transaction-report/', views.transaction_report, name='transaction_report'),
    path('reports/low-stock-report/', views.low_stock_report, name='low_stock_report'),
    
    # API endpoints
    path('api/products/', views.product_api_list, name='product_api_list'),
    path('api/products/<int:pk>/', views.product_api_detail, name='product_api_detail'),
    path('api/products/<int:product_id>/stock-summary/', views.product_stock_summary_api, name='product_stock_summary_api'),
    path('api/stock/', views.stock_api_list, name='stock_api_list'),
    path('api/stock/update/', views.stock_update_api, name='stock_update_api'),
    path('api/transactions/', views.transaction_api_list, name='transaction_api_list'),
]