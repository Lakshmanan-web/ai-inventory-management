from django.db import models
from inventory.models import Product
from django.contrib.auth import get_user_model

User = get_user_model()

class SalesData(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    date = models.DateField()
    quantity_sold = models.PositiveIntegerField()
    revenue = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['product', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.product.name} - {self.date} ({self.quantity_sold} units)"
    
    def save(self, *args, **kwargs):
        if not self.revenue:
            self.revenue = self.quantity_sold * self.unit_price
        super().save(*args, **kwargs)

class Forecast(models.Model):
    FORECAST_MODELS = [
        ('prophet', 'Facebook Prophet'),
        ('arima', 'ARIMA'),
        ('linear', 'Linear Regression'),
        ('exponential', 'Exponential Smoothing'),
    ]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    model_type = models.CharField(max_length=20, choices=FORECAST_MODELS)
    forecast_date = models.DateField()
    predicted_quantity = models.PositiveIntegerField()
    confidence_lower = models.PositiveIntegerField(blank=True, null=True)
    confidence_upper = models.PositiveIntegerField(blank=True, null=True)
    accuracy_score = models.FloatField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['product', 'model_type', 'forecast_date']
        ordering = ['-forecast_date']
    
    def __str__(self):
        return f"{self.product.name} - {self.forecast_date} ({self.predicted_quantity})"

class ForecastModel(models.Model):
    MODEL_TYPES = [
        ('prophet', 'Facebook Prophet'),
        ('arima', 'ARIMA'),
        ('linear', 'Linear Regression'),
        ('exponential', 'Exponential Smoothing'),
    ]
    
    name = models.CharField(max_length=100)
    model_type = models.CharField(max_length=20, choices=MODEL_TYPES)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    parameters = models.JSONField(default=dict)  # Store model parameters
    accuracy_score = models.FloatField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.model_type})"

class SeasonalPattern(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    month = models.PositiveIntegerField()  # 1-12
    average_demand = models.FloatField()
    seasonality_factor = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['product', 'month']
    
    def __str__(self):
        return f"{self.product.name} - Month {self.month}"
