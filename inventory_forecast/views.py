from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Avg, F, Q
from django.utils import timezone
from datetime import timedelta
import json

from inventory.models import Product, Transaction, Alert, Category
from forecasting.models import SalesData, Forecast
from users.models import CustomUser

@login_required
def dashboard(request):
    """Main dashboard view with key metrics and charts"""
    
    # Get date range for analytics
    today = timezone.now().date()
    last_30_days = today - timedelta(days=30)
    last_7_days = today - timedelta(days=7)
    
    # Key metrics
    total_products = Product.objects.filter(is_active=True).count()
    total_categories = Category.objects.count()
    total_users = CustomUser.objects.count()
    
    # Stock metrics
    low_stock_products = Product.objects.filter(
        is_active=True
    ).annotate(
        current_stock=Sum('stock__quantity')
    ).filter(
        current_stock__lt=F('reorder_level')
    ).count()
    
    # Transaction metrics
    recent_transactions = Transaction.objects.filter(
        created_at__date__gte=last_7_days
    ).count()
    
    total_revenue = Transaction.objects.filter(
        transaction_type='out',
        created_at__date__gte=last_30_days
    ).aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    # Alert metrics
    unread_alerts = Alert.objects.filter(is_read=False).count()
    
    # Recent activity
    recent_products = Product.objects.filter(
        is_active=True
    ).order_by('-created_at')[:5]
    
    recent_transactions_list = Transaction.objects.select_related('product').order_by('-created_at')[:10]
    
    # Chart data for sales trend
    sales_data = SalesData.objects.filter(
        date__gte=last_30_days
    ).values('date').annotate(
        total_sales=Sum('revenue'),
        total_quantity=Sum('quantity_sold')
    ).order_by('date')
    
    sales_chart_data = {
        'labels': [item['date'].strftime('%Y-%m-%d') for item in sales_data],
        'revenue': [float(item['total_sales']) for item in sales_data],
        'quantity': [item['total_quantity'] for item in sales_data]
    }
    
    # Top selling products
    top_products = Product.objects.filter(
        is_active=True
    ).annotate(
        total_sales=Sum('transaction__total_amount', filter=Q(transaction__transaction_type='out'))
    ).order_by('-total_sales')[:5]
    
    context = {
        'total_products': total_products,
        'total_categories': total_categories,
        'total_users': total_users,
        'low_stock_products': low_stock_products,
        'recent_transactions': recent_transactions,
        'total_revenue': total_revenue,
        'unread_alerts': unread_alerts,
        'recent_products': recent_products,
        'recent_transactions_list': recent_transactions_list,
        'sales_chart_data': json.dumps(sales_chart_data),
        'top_products': top_products,
    }
    
    return render(request, 'dashboard.html', context)

@login_required
def profile(request):
    """User profile view"""
    return render(request, 'profile.html')

def home(request):
    """Landing page for non-authenticated users"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html') 