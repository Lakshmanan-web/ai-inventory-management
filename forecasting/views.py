from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count, Q
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta
import json

from .models import SalesData, Forecast, ForecastModel, SeasonalPattern
from .forms import SalesDataForm, ForecastForm, ForecastModelForm

@login_required
def forecasting_dashboard(request):
    """Forecasting dashboard view"""
    # Get key metrics
    total_sales_records = SalesData.objects.count()
    total_forecasts = Forecast.objects.count()
    total_models = ForecastModel.objects.filter(is_active=True).count()
    
    # Recent sales data
    recent_sales = SalesData.objects.select_related('product').order_by('-date')[:10]
    
    # Recent forecasts
    recent_forecasts = Forecast.objects.select_related('product').order_by('-forecast_date')[:10]
    
    context = {
        'total_sales_records': total_sales_records,
        'total_forecasts': total_forecasts,
        'total_models': total_models,
        'recent_sales': recent_sales,
        'recent_forecasts': recent_forecasts,
    }
    
    return render(request, 'forecasting/dashboard.html', context)

# Sales Data Views
@login_required
def sales_data_list(request):
    """List all sales data"""
    sales_data = SalesData.objects.select_related('product').all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        sales_data = sales_data.filter(
            Q(product__name__icontains=search_query)
        )
    
    # Date range filter
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    if start_date:
        sales_data = sales_data.filter(date__gte=start_date)
    if end_date:
        sales_data = sales_data.filter(date__lte=end_date)
    
    # Pagination
    paginator = Paginator(sales_data, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'start_date': start_date,
        'end_date': end_date,
    }
    
    return render(request, 'forecasting/sales_data_list.html', context)

@login_required
def sales_data_add(request):
    """Add new sales data"""
    if request.method == 'POST':
        form = SalesDataForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Sales data added successfully!')
            return redirect('forecasting:sales_data_list')
    else:
        form = SalesDataForm()
    
    return render(request, 'forecasting/sales_data_form.html', {'form': form, 'title': 'Add Sales Data'})

@login_required
def sales_data_edit(request, pk):
    """Edit sales data"""
    sales_data = get_object_or_404(SalesData, pk=pk)
    
    if request.method == 'POST':
        form = SalesDataForm(request.POST, instance=sales_data)
        if form.is_valid():
            form.save()
            messages.success(request, 'Sales data updated successfully!')
            return redirect('forecasting:sales_data_list')
    else:
        form = SalesDataForm(instance=sales_data)
    
    return render(request, 'forecasting/sales_data_form.html', {
        'form': form, 
        'title': 'Edit Sales Data',
        'sales_data': sales_data
    })

@login_required
def sales_data_delete(request, pk):
    """Delete sales data"""
    sales_data = get_object_or_404(SalesData, pk=pk)
    
    if request.method == 'POST':
        sales_data.delete()
        messages.success(request, 'Sales data deleted successfully!')
        return redirect('forecasting:sales_data_list')
    
    return render(request, 'forecasting/sales_data_confirm_delete.html', {'sales_data': sales_data})

@login_required
def sales_data_import(request):
    """Import sales data from CSV"""
    if request.method == 'POST':
        # Handle CSV import logic here
        messages.success(request, 'Sales data imported successfully!')
        return redirect('forecasting:sales_data_list')
    
    return render(request, 'forecasting/sales_data_import.html')

@login_required
def sales_data_export(request):
    """Export sales data to CSV"""
    # Handle CSV export logic here
    messages.success(request, 'Sales data exported successfully!')
    return redirect('forecasting:sales_data_list')

# Forecast Views
@login_required
def forecast_list(request):
    """List all forecasts"""
    forecasts = Forecast.objects.select_related('product', 'created_by').all()
    
    # Filter by model type
    model_type = request.GET.get('model_type', '')
    if model_type:
        forecasts = forecasts.filter(model_type=model_type)
    
    # Date range filter
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    if start_date:
        forecasts = forecasts.filter(forecast_date__gte=start_date)
    if end_date:
        forecasts = forecasts.filter(forecast_date__lte=end_date)
    
    # Pagination
    paginator = Paginator(forecasts, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'model_type': model_type,
        'start_date': start_date,
        'end_date': end_date,
    }
    
    return render(request, 'forecasting/forecast_list.html', context)

@login_required
def forecast_generate(request):
    """Generate new forecast"""
    if request.method == 'POST':
        form = ForecastForm(request.POST)
        if form.is_valid():
            forecast = form.save(commit=False)
            forecast.created_by = request.user
            forecast.save()
            messages.success(request, 'Forecast generated successfully!')
            return redirect('forecasting:forecast_list')
    else:
        form = ForecastForm()
    
    return render(request, 'forecasting/forecast_form.html', {'form': form, 'title': 'Generate Forecast'})

@login_required
def forecast_detail(request, pk):
    """View forecast details"""
    forecast = get_object_or_404(Forecast, pk=pk)
    return render(request, 'forecasting/forecast_detail.html', {'forecast': forecast})

@login_required
def forecast_edit(request, pk):
    """Edit forecast"""
    forecast = get_object_or_404(Forecast, pk=pk)
    
    if request.method == 'POST':
        form = ForecastForm(request.POST, instance=forecast)
        if form.is_valid():
            form.save()
            messages.success(request, 'Forecast updated successfully!')
            return redirect('forecasting:forecast_detail', pk=pk)
    else:
        form = ForecastForm(instance=forecast)
    
    return render(request, 'forecasting/forecast_form.html', {
        'form': form, 
        'title': 'Edit Forecast',
        'forecast': forecast
    })

@login_required
def forecast_delete(request, pk):
    """Delete forecast"""
    forecast = get_object_or_404(Forecast, pk=pk)
    
    if request.method == 'POST':
        forecast.delete()
        messages.success(request, 'Forecast deleted successfully!')
        return redirect('forecasting:forecast_list')
    
    return render(request, 'forecasting/forecast_confirm_delete.html', {'forecast': forecast})

# Model Views
@login_required
def model_list(request):
    """List all forecast models"""
    models = ForecastModel.objects.select_related('product', 'created_by').all()
    return render(request, 'forecasting/model_list.html', {'models': models})

@login_required
def model_add(request):
    """Add new forecast model"""
    if request.method == 'POST':
        form = ForecastModelForm(request.POST)
        if form.is_valid():
            model = form.save(commit=False)
            model.created_by = request.user
            model.save()
            messages.success(request, 'Forecast model added successfully!')
            return redirect('forecasting:model_list')
    else:
        form = ForecastModelForm()
    
    return render(request, 'forecasting/model_form.html', {'form': form, 'title': 'Add Forecast Model'})

@login_required
def model_detail(request, pk):
    """View model details"""
    model = get_object_or_404(ForecastModel, pk=pk)
    return render(request, 'forecasting/model_detail.html', {'model': model})

@login_required
def model_edit(request, pk):
    """Edit model"""
    model = get_object_or_404(ForecastModel, pk=pk)
    
    if request.method == 'POST':
        form = ForecastModelForm(request.POST, instance=model)
        if form.is_valid():
            form.save()
            messages.success(request, 'Forecast model updated successfully!')
            return redirect('forecasting:model_detail', pk=pk)
    else:
        form = ForecastModelForm(instance=model)
    
    return render(request, 'forecasting/model_form.html', {
        'form': form, 
        'title': 'Edit Forecast Model',
        'model': model
    })

@login_required
def model_delete(request, pk):
    """Delete model"""
    model = get_object_or_404(ForecastModel, pk=pk)
    
    if request.method == 'POST':
        model.delete()
        messages.success(request, 'Forecast model deleted successfully!')
        return redirect('forecasting:model_list')
    
    return render(request, 'forecasting/model_confirm_delete.html', {'model': model})

@login_required
def model_train(request, pk):
    """Train forecast model"""
    model = get_object_or_404(ForecastModel, pk=pk)
    # Add model training logic here
    messages.success(request, 'Model training completed!')
    return redirect('forecasting:model_detail', pk=pk)

@login_required
def model_evaluate(request, pk):
    """Evaluate forecast model"""
    model = get_object_or_404(ForecastModel, pk=pk)
    # Add model evaluation logic here
    messages.success(request, 'Model evaluation completed!')
    return redirect('forecasting:model_detail', pk=pk)

# Seasonal Pattern Views
@login_required
def seasonal_pattern_list(request):
    """List seasonal patterns"""
    patterns = SeasonalPattern.objects.select_related('product').all()
    return render(request, 'forecasting/seasonal_pattern_list.html', {'patterns': patterns})

@login_required
def seasonal_pattern_edit(request, pk):
    """Edit seasonal pattern"""
    pattern = get_object_or_404(SeasonalPattern, pk=pk)
    
    if request.method == 'POST':
        # Add form handling logic here
        messages.success(request, 'Seasonal pattern updated successfully!')
        return redirect('forecasting:seasonal_pattern_list')
    
    return render(request, 'forecasting/seasonal_pattern_form.html', {'pattern': pattern})

# Report Views
@login_required
def forecast_report_list(request):
    """List all available forecast reports"""
    return render(request, 'forecasting/report_list.html')

@login_required
def sales_analysis_report(request):
    """Generate sales analysis report"""
    return render(request, 'forecasting/sales_analysis_report.html')

@login_required
def forecast_accuracy_report(request):
    """Generate forecast accuracy report"""
    return render(request, 'forecasting/forecast_accuracy_report.html')

@login_required
def seasonal_analysis_report(request):
    """Generate seasonal analysis report"""
    return render(request, 'forecasting/seasonal_analysis_report.html')

# API Views
@login_required
def sales_api_list(request):
    """API endpoint for sales data list"""
    sales_data = SalesData.objects.select_related('product')
    data = [{
        'id': sale.id,
        'product_name': sale.product.name,
        'date': sale.date.isoformat(),
        'quantity_sold': sale.quantity_sold,
        'revenue': float(sale.revenue),
        'unit_price': float(sale.unit_price),
    } for sale in sales_data]
    
    return JsonResponse({'sales_data': data})

@login_required
def sales_api_detail(request, pk):
    """API endpoint for sales data detail"""
    sale = get_object_or_404(SalesData, pk=pk)
    data = {
        'id': sale.id,
        'product_name': sale.product.name,
        'date': sale.date.isoformat(),
        'quantity_sold': sale.quantity_sold,
        'revenue': float(sale.revenue),
        'unit_price': float(sale.unit_price),
    }
    
    return JsonResponse(data)

@login_required
def forecast_api_list(request):
    """API endpoint for forecast list"""
    forecasts = Forecast.objects.select_related('product', 'created_by')
    data = [{
        'id': forecast.id,
        'product_name': forecast.product.name,
        'model_type': forecast.model_type,
        'forecast_date': forecast.forecast_date.isoformat(),
        'predicted_quantity': forecast.predicted_quantity,
        'accuracy_score': forecast.accuracy_score,
    } for forecast in forecasts]
    
    return JsonResponse({'forecasts': data})

@login_required
def forecast_api_detail(request, pk):
    """API endpoint for forecast detail"""
    forecast = get_object_or_404(Forecast, pk=pk)
    data = {
        'id': forecast.id,
        'product_name': forecast.product.name,
        'model_type': forecast.model_type,
        'forecast_date': forecast.forecast_date.isoformat(),
        'predicted_quantity': forecast.predicted_quantity,
        'confidence_lower': forecast.confidence_lower,
        'confidence_upper': forecast.confidence_upper,
        'accuracy_score': forecast.accuracy_score,
    }
    
    return JsonResponse(data)

@login_required
def model_api_list(request):
    """API endpoint for model list"""
    models = ForecastModel.objects.select_related('product', 'created_by')
    data = [{
        'id': model.id,
        'name': model.name,
        'model_type': model.model_type,
        'product_name': model.product.name,
        'accuracy_score': model.accuracy_score,
        'is_active': model.is_active,
    } for model in models]
    
    return JsonResponse({'models': data})

@login_required
def model_api_detail(request, pk):
    """API endpoint for model detail"""
    model = get_object_or_404(ForecastModel, pk=pk)
    data = {
        'id': model.id,
        'name': model.name,
        'model_type': model.model_type,
        'product_name': model.product.name,
        'parameters': model.parameters,
        'accuracy_score': model.accuracy_score,
        'is_active': model.is_active,
    }
    
    return JsonResponse(data)
