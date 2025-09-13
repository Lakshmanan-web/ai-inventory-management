from django.contrib import admin
from .models import SalesData, Forecast, ForecastModel, SeasonalPattern

@admin.register(SalesData)
class SalesDataAdmin(admin.ModelAdmin):
    list_display = ('product', 'date', 'quantity_sold', 'revenue', 'unit_price')
    list_filter = ('date', 'product__category')
    search_fields = ('product__name',)
    ordering = ('-date',)
    readonly_fields = ('revenue',)

@admin.register(Forecast)
class ForecastAdmin(admin.ModelAdmin):
    list_display = ('product', 'model_type', 'forecast_date', 'predicted_quantity', 'accuracy_score', 'created_by')
    list_filter = ('model_type', 'forecast_date', 'product__category')
    search_fields = ('product__name',)
    ordering = ('-forecast_date',)

@admin.register(ForecastModel)
class ForecastModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'model_type', 'product', 'accuracy_score', 'is_active', 'created_by')
    list_filter = ('model_type', 'is_active', 'product__category')
    search_fields = ('name', 'product__name')
    ordering = ('name',)

@admin.register(SeasonalPattern)
class SeasonalPatternAdmin(admin.ModelAdmin):
    list_display = ('product', 'month', 'average_demand', 'seasonality_factor')
    list_filter = ('month', 'product__category')
    search_fields = ('product__name',)
    ordering = ('product__name', 'month')
