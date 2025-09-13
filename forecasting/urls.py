from django.urls import path
from . import views

app_name = 'forecasting'

urlpatterns = [
    # Dashboard and overview
    path('', views.forecasting_dashboard, name='dashboard'),
    
    # Sales data management
    path('sales/', views.sales_data_list, name='sales_data_list'),
    path('sales/add/', views.sales_data_add, name='sales_data_add'),
    path('sales/<int:pk>/edit/', views.sales_data_edit, name='sales_data_edit'),
    path('sales/<int:pk>/delete/', views.sales_data_delete, name='sales_data_delete'),
    path('sales/import/', views.sales_data_import, name='sales_data_import'),
    path('sales/export/', views.sales_data_export, name='sales_data_export'),
    
    # Forecast management
    path('forecasts/', views.forecast_list, name='forecast_list'),
    path('forecasts/generate/', views.forecast_generate, name='forecast_generate'),
    path('forecasts/<int:pk>/', views.forecast_detail, name='forecast_detail'),
    path('forecasts/<int:pk>/edit/', views.forecast_edit, name='forecast_edit'),
    path('forecasts/<int:pk>/delete/', views.forecast_delete, name='forecast_delete'),
    
    # Model management
    path('models/', views.model_list, name='model_list'),
    path('models/add/', views.model_add, name='model_add'),
    path('models/<int:pk>/', views.model_detail, name='model_detail'),
    path('models/<int:pk>/edit/', views.model_edit, name='model_edit'),
    path('models/<int:pk>/delete/', views.model_delete, name='model_delete'),
    path('models/<int:pk>/train/', views.model_train, name='model_train'),
    path('models/<int:pk>/evaluate/', views.model_evaluate, name='model_evaluate'),
    
    # Seasonal patterns
    path('seasonal-patterns/', views.seasonal_pattern_list, name='seasonal_pattern_list'),
    path('seasonal-patterns/<int:pk>/edit/', views.seasonal_pattern_edit, name='seasonal_pattern_edit'),
    
    # Reports and analytics
    path('reports/', views.forecast_report_list, name='report_list'),
    path('reports/sales-analysis/', views.sales_analysis_report, name='sales_analysis'),
    path('reports/forecast-accuracy/', views.forecast_accuracy_report, name='forecast_accuracy'),
    path('reports/seasonal-analysis/', views.seasonal_analysis_report, name='seasonal_analysis'),
    
    # API endpoints
    path('api/sales/', views.sales_api_list, name='sales_api_list'),
    path('api/sales/<int:pk>/', views.sales_api_detail, name='sales_api_detail'),
    path('api/forecasts/', views.forecast_api_list, name='forecast_api_list'),
    path('api/forecasts/<int:pk>/', views.forecast_api_detail, name='forecast_api_detail'),
    path('api/models/', views.model_api_list, name='model_api_list'),
    path('api/models/<int:pk>/', views.model_api_detail, name='model_api_detail'),
] 