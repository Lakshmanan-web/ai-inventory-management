from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Q, F
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.utils import timezone
from datetime import timedelta
import json
import pandas as pd
import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from .models import Product, Category, Stock, Transaction, Alert
from .forms import ProductForm, CategoryForm, StockForm, TransactionForm

@login_required
def inventory_dashboard(request):
    """Inventory dashboard view"""
    # Get key metrics
    total_products = Product.objects.filter(is_active=True).count()
    total_categories = Category.objects.count()
    low_stock_products = Product.objects.filter(
        is_active=True
    ).annotate(
        current_stock=Sum('stock__quantity')
    ).filter(
        current_stock__lt=F('reorder_level')
    ).count()
    
    # Recent transactions
    recent_transactions = Transaction.objects.select_related('product').order_by('-created_at')[:10]
    
    # Products by category
    products_by_category = Category.objects.annotate(
        product_count=Count('products')
    ).order_by('-product_count')[:5]
    
    context = {
        'total_products': total_products,
        'total_categories': total_categories,
        'low_stock_products': low_stock_products,
        'recent_transactions': recent_transactions,
        'products_by_category': products_by_category,
    }
    
    return render(request, 'inventory/dashboard.html', context)

# Product Views
@login_required
def product_list(request):
    """List all products with search and filtering"""
    products = Product.objects.filter(is_active=True).select_related('category')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(sku__icontains=search_query) |
            Q(barcode__icontains=search_query)
        )
    
    # Category filter
    category_filter = request.GET.get('category', '')
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    # Order by name for consistent pagination
    products = products.order_by('name')
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter,
    }
    
    return render(request, 'inventory/product_list.html', context)

@login_required
def product_add(request):
    """Add a new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('inventory:product_list')
    else:
        form = ProductForm()
    
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Add Product'})

@login_required
def product_detail(request, pk):
    """View product details"""
    product = get_object_or_404(Product, pk=pk)
    stock_items = product.stock_set.all()
    transactions = product.transaction_set.all().order_by('-created_at')[:10]
    
    context = {
        'product': product,
        'stock_items': stock_items,
        'transactions': transactions,
    }
    
    return render(request, 'inventory/product_detail.html', context)

@login_required
def product_edit(request, pk):
    """Edit a product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('inventory:product_detail', pk=pk)
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'inventory/product_form.html', {
        'form': form, 
        'title': 'Edit Product',
        'product': product
    })

@login_required
def product_delete(request, pk):
    """Delete a product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product.is_active = False
        product.save()
        messages.success(request, 'Product deleted successfully!')
        return redirect('inventory:product_list')
    
    return render(request, 'inventory/product_confirm_delete.html', {'product': product})

# Category Views
@login_required
def category_list(request):
    """List all categories"""
    categories = Category.objects.all()
    return render(request, 'inventory/category_list.html', {'categories': categories})

@login_required
def category_add(request):
    """Add a new category"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('inventory:category_list')
    else:
        form = CategoryForm()
    
    return render(request, 'inventory/category_form.html', {'form': form, 'title': 'Add Category'})

@login_required
def category_edit(request, pk):
    """Edit a category"""
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('inventory:category_list')
    else:
        form = CategoryForm(instance=category)
    
    return render(request, 'inventory/category_form.html', {
        'form': form, 
        'title': 'Edit Category',
        'category': category
    })

@login_required
def category_delete(request, pk):
    """Delete a category"""
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
        return redirect('inventory:category_list')
    
    return render(request, 'inventory/category_confirm_delete.html', {'category': category})

# Stock Views
@login_required
def stock_list(request):
    """List all stock items with sorting and ordering"""
    stock_items = Stock.objects.select_related('product').all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        stock_items = stock_items.filter(
            Q(product__name__icontains=search_query) |
            Q(batch_number__icontains=search_query) |
            Q(location__icontains=search_query)
        )
    
    # Sorting functionality
    sort_by = request.GET.get('sort', 'product__name')
    order = request.GET.get('order', 'asc')
    
    # Valid sort fields
    valid_sorts = {
        'product_name': 'product__name',
        'quantity': 'quantity',
        'expiry_date': 'expiry_date',
        'location': 'location',
        'batch_number': 'batch_number',
        'created_at': 'created_at'
    }
    
    if sort_by in valid_sorts:
        sort_field = valid_sorts[sort_by]
        if order == 'desc':
            sort_field = '-' + sort_field
        stock_items = stock_items.order_by(sort_field)
    else:
        stock_items = stock_items.order_by('product__name')
    
    # Calculate total stock and low stock items
    total_stock = stock_items.aggregate(total=Sum('quantity'))['total'] or 0
    low_stock_items = stock_items.filter(
        quantity__lte=F('product__reorder_level')
    ).count()
    
    # Pagination
    paginator = Paginator(stock_items, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'order': order,
        'total_stock': total_stock,
        'low_stock_items': low_stock_items,
    }
    
    return render(request, 'inventory/stock_list.html', context)

@login_required
def stock_add(request):
    """Add new stock"""
    if request.method == 'POST':
        form = StockForm(request.POST)
        if form.is_valid():
            stock = form.save()
            messages.success(request, 'Stock added successfully!')
            return redirect('inventory:stock_list')
    else:
        form = StockForm()
    
    return render(request, 'inventory/stock_form.html', {'form': form, 'title': 'Add Stock'})

@login_required
def stock_edit(request, pk):
    """Edit stock"""
    stock = get_object_or_404(Stock, pk=pk)
    
    if request.method == 'POST':
        form = StockForm(request.POST, instance=stock)
        if form.is_valid():
            form.save()
            messages.success(request, 'Stock updated successfully!')
            return redirect('inventory:stock_list')
    else:
        form = StockForm(instance=stock)
    
    return render(request, 'inventory/stock_form.html', {
        'form': form, 
        'title': 'Edit Stock',
        'stock': stock
    })

@login_required
def stock_delete(request, pk):
    """Delete stock"""
    stock = get_object_or_404(Stock, pk=pk)
    
    if request.method == 'POST':
        stock.delete()
        messages.success(request, 'Stock deleted successfully!')
        return redirect('inventory:stock_list')
    
    return render(request, 'inventory/stock_confirm_delete.html', {'stock': stock})

# Transaction Views
@login_required
def transaction_list(request):
    """List all transactions"""
    transactions = Transaction.objects.select_related('product', 'created_by').all()
    
    # Filter by transaction type
    transaction_type = request.GET.get('type', '')
    if transaction_type:
        transactions = transactions.filter(transaction_type=transaction_type)
    
    # Date range filter
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    if start_date:
        transactions = transactions.filter(created_at__date__gte=start_date)
    if end_date:
        transactions = transactions.filter(created_at__date__lte=end_date)
    
    # Order by created_at for consistent pagination
    transactions = transactions.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(transactions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'transaction_type': transaction_type,
        'start_date': start_date,
        'end_date': end_date,
    }
    
    return render(request, 'inventory/transaction_list.html', context)

@login_required
def transaction_add(request):
    """Add new transaction"""
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.created_by = request.user
            transaction.save()
            messages.success(request, 'Transaction added successfully!')
            return redirect('inventory:transaction_list')
    else:
        form = TransactionForm()
    
    return render(request, 'inventory/transaction_form.html', {'form': form, 'title': 'Add Transaction'})

@login_required
def transaction_detail(request, pk):
    """View transaction details"""
    transaction = get_object_or_404(Transaction, pk=pk)
    return render(request, 'inventory/transaction_detail.html', {'transaction': transaction})

@login_required
def transaction_edit(request, pk):
    """Edit transaction"""
    transaction = get_object_or_404(Transaction, pk=pk)
    
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully!')
            return redirect('inventory:transaction_detail', pk=pk)
    else:
        form = TransactionForm(instance=transaction)
    
    return render(request, 'inventory/transaction_form.html', {
        'form': form, 
        'title': 'Edit Transaction',
        'transaction': transaction
    })

@login_required
def transaction_delete(request, pk):
    """Delete transaction"""
    transaction = get_object_or_404(Transaction, pk=pk)
    
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Transaction deleted successfully!')
        return redirect('inventory:transaction_list')
    
    return render(request, 'inventory/transaction_confirm_delete.html', {'transaction': transaction})

# Alert Views
@login_required
def alert_list(request):
    """List all alerts"""
    alerts = Alert.objects.select_related('product').filter(is_read=False).order_by('-created_at')
    
    # Filter by alert type
    alert_type = request.GET.get('type', '')
    if alert_type:
        alerts = alerts.filter(alert_type=alert_type)
    
    # Pagination
    paginator = Paginator(alerts, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get alert counts for summary
    unread_count = Alert.objects.filter(is_read=False).count()
    low_stock_count = Alert.objects.filter(alert_type='low_stock', is_read=False).count()
    expiry_count = Alert.objects.filter(alert_type='expiry', is_read=False).count()
    reorder_count = Alert.objects.filter(alert_type='reorder', is_read=False).count()
    
    context = {
        'alerts': page_obj,
        'alert_type': alert_type,
        'unread_count': unread_count,
        'low_stock_count': low_stock_count,
        'expiry_count': expiry_count,
        'reorder_count': reorder_count,
    }
    
    return render(request, 'inventory/alert_list.html', context)

@login_required
def alert_mark_read(request, pk):
    """Mark alert as read"""
    alert = get_object_or_404(Alert, pk=pk)
    alert.is_read = True
    alert.save()
    messages.success(request, 'Alert marked as read!')
    return redirect('inventory:alert_list')

@login_required
def alert_mark_all_read(request):
    """Mark all alerts as read"""
    Alert.objects.filter(is_read=False).update(is_read=True)
    messages.success(request, 'All alerts marked as read!')
    return redirect('inventory:alert_list')

# Report Views
@login_required
def report_list(request):
    """List all available reports"""
    return render(request, 'inventory/report_list.html')

@login_required
def inventory_summary_report(request):
    """Generate inventory summary report"""
    products = Product.objects.filter(is_active=True).select_related('category')
    
    # Calculate summary statistics
    total_products = products.count()
    total_value = sum(product.stock_value for product in products)
    low_stock_count = sum(1 for product in products if product.current_stock < product.reorder_level)
    
    context = {
        'products': products,
        'total_products': total_products,
        'total_value': total_value,
        'low_stock_count': low_stock_count,
    }
    
    return render(request, 'inventory/inventory_summary_report.html', context)

@login_required
def transaction_report(request):
    """Generate transaction report"""
    transactions = Transaction.objects.select_related('product').all()
    
    # Date range filter
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    if start_date:
        transactions = transactions.filter(created_at__date__gte=start_date)
    if end_date:
        transactions = transactions.filter(created_at__date__lte=end_date)
    
    # Summary statistics
    total_transactions = transactions.count()
    total_revenue = transactions.filter(transaction_type='out').aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    context = {
        'transactions': transactions,
        'total_transactions': total_transactions,
        'total_revenue': total_revenue,
        'start_date': start_date,
        'end_date': end_date,
    }
    
    return render(request, 'inventory/transaction_report.html', context)

@login_required
def low_stock_report(request):
    """Generate low stock report"""
    low_stock_products = Product.objects.filter(
        is_active=True
    ).annotate(
        current_stock=Sum('stock__quantity')
    ).filter(
        current_stock__lt=F('reorder_level')
    ).select_related('category')
    
    # Calculate additional statistics
    out_of_stock_count = sum(1 for product in low_stock_products if product.current_stock == 0)
    critical_count = sum(1 for product in low_stock_products if product.current_stock < product.reorder_level // 2)
    total_value = sum(product.stock_value for product in low_stock_products)
    
    return render(request, 'inventory/low_stock_report.html', {
        'low_stock_products': low_stock_products,
        'out_of_stock_count': out_of_stock_count,
        'critical_count': critical_count,
        'total_value': total_value,
    })

# API Views
@login_required
def product_api_list(request):
    """API endpoint for product list with enhanced data for real-time updates"""
    products = Product.objects.select_related('category').all()
    data = [{
        'id': product.id,
        'name': product.name,
        'sku': product.sku,
        'category_name': product.category.name if product.category else 'No Category',
        'unit_price': float(product.unit_price),
        'current_stock': product.current_stock,
        'reorder_level': product.reorder_level,
        'is_active': product.is_active,
        'cost_price': float(product.cost_price) if product.cost_price else 0.0,
        'stock_value': float(product.stock_value) if hasattr(product, 'stock_value') else 0.0,
    } for product in products]
    
    return JsonResponse(data, safe=False)

@login_required
def product_api_detail(request, pk):
    """API endpoint for product detail"""
    product = get_object_or_404(Product, pk=pk)
    data = {
        'id': product.id,
        'name': product.name,
        'sku': product.sku,
        'category': product.category.name,
        'unit_price': float(product.unit_price),
        'cost_price': float(product.cost_price),
        'current_stock': product.current_stock,
        'reorder_level': product.reorder_level,
        'stock_value': float(product.stock_value),
    }
    
    return JsonResponse(data)

@login_required
def stock_api_list(request):
    """API endpoint for stock list with real-time updates support"""
    stock_items = Stock.objects.select_related('product', 'product__category')
    
    # Support filtering by product
    product_id = request.GET.get('product_id')
    if product_id:
        stock_items = stock_items.filter(product_id=product_id)
    
    data = [{
        'id': stock.id,
        'product_id': stock.product.id,
        'product_name': stock.product.name,
        'product_sku': stock.product.sku,
        'quantity': stock.quantity,
        'expiry_date': stock.expiry_date.isoformat() if stock.expiry_date else None,
        'batch_number': stock.batch_number,
        'location': stock.location,
        'is_expired': stock.expiry_date < timezone.now().date() if stock.expiry_date else False,
        'days_to_expiry': (stock.expiry_date - timezone.now().date()).days if stock.expiry_date else None,
        'created_at': stock.created_at.isoformat(),
        'updated_at': stock.updated_at.isoformat(),
    } for stock in stock_items]
    
    return JsonResponse({'stock_items': data})

@login_required
def transaction_api_list(request):
    """API endpoint for transaction list"""
    transactions = Transaction.objects.select_related('product', 'created_by')
    data = [{
        'id': transaction.id,
        'product_name': transaction.product.name,
        'transaction_type': transaction.transaction_type,
        'quantity': transaction.quantity,
        'total_amount': float(transaction.total_amount),
        'created_by': transaction.created_by.username,
        'created_at': transaction.created_at.isoformat(),
    } for transaction in transactions]
    
    return JsonResponse({'transactions': data})

@login_required
def stock_update_api(request):
    """API endpoint for real-time stock updates"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            stock_id = data.get('stock_id')
            new_quantity = data.get('quantity')
            
            if not stock_id or new_quantity is None:
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            if new_quantity < 0:
                return JsonResponse({'error': 'Quantity cannot be negative'}, status=400)
            
            stock = get_object_or_404(Stock, id=stock_id)
            old_quantity = stock.quantity
            stock.quantity = new_quantity
            stock.save()
            
            # Create transaction record
            transaction_type = 'IN' if new_quantity > old_quantity else 'OUT'
            quantity_diff = abs(new_quantity - old_quantity)
            
            Transaction.objects.create(
                product=stock.product,
                transaction_type=transaction_type,
                quantity=quantity_diff,
                unit_price=stock.product.unit_price,
                total_amount=quantity_diff * stock.product.unit_price,
                notes=f'Real-time stock update via API',
                created_by=request.user
            )
            
            # Update product current stock
            stock.product.update_current_stock()
            
            return JsonResponse({
                'success': True,
                'message': 'Stock updated successfully',
                'old_quantity': old_quantity,
                'new_quantity': new_quantity,
                'current_stock': stock.product.current_stock
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
def product_stock_summary_api(request, product_id):
    """API endpoint for product stock summary"""
    product = get_object_or_404(Product, id=product_id)
    
    stock_items = Stock.objects.filter(product=product)
    total_stock = sum(stock.quantity for stock in stock_items)
    
    # Calculate expiring stock (within 30 days)
    thirty_days_from_now = timezone.now().date() + timedelta(days=30)
    expiring_stock = stock_items.filter(
        expiry_date__lte=thirty_days_from_now,
        expiry_date__gte=timezone.now().date()
    )
    
    # Calculate expired stock
    expired_stock = stock_items.filter(expiry_date__lt=timezone.now().date())
    
    data = {
        'product_id': product.id,
        'product_name': product.name,
        'product_sku': product.sku,
        'current_stock': product.current_stock,
        'total_stock_items': stock_items.count(),
        'total_quantity': total_stock,
        'reorder_level': product.reorder_level,
        'is_low_stock': total_stock <= product.reorder_level,
        'expiring_soon_count': expiring_stock.count(),
        'expiring_soon_quantity': sum(stock.quantity for stock in expiring_stock),
        'expired_count': expired_stock.count(),
        'expired_quantity': sum(stock.quantity for stock in expired_stock),
        'stock_value': float(total_stock * product.unit_price),
        'last_updated': timezone.now().isoformat(),
    }
    
    return JsonResponse(data)

# Excel Import/Export Views
@login_required
def product_import_excel(request):
    """Import products from Excel file with AI assistance"""
    if request.method == 'POST':
        if 'excel_file' not in request.FILES:
            messages.error(request, 'Please select an Excel file to import.')
            return render(request, 'inventory/product_import_excel.html')
        
        excel_file = request.FILES['excel_file']
        
        # Accept any Excel file format
        if not excel_file.name.lower().endswith(('.xlsx', '.xls', '.csv')):
            messages.error(request, 'Please upload a valid Excel or CSV file')
            return render(request, 'inventory/product_import_excel.html')
        
        try:
            # Read Excel file with AI column detection
            if excel_file.name.lower().endswith('.csv'):
                df = pd.read_csv(excel_file)
            else:
                df = pd.read_excel(excel_file)
            
            # AI-powered column mapping
            column_mapping = ai_detect_columns(df.columns.tolist())
            
            # Store mapping in session for confirmation
            request.session['excel_column_mapping'] = column_mapping
            request.session['excel_data'] = df.to_dict('records')
            
            return render(request, 'inventory/product_import_confirm.html', {
                'column_mapping': column_mapping,
                'sample_data': df.head(3).to_dict('records'),
                'total_rows': len(df)
            })
            
        except Exception as e:
            messages.error(request, f'Error processing Excel file: {str(e)}')
            return render(request, 'inventory/product_import_excel.html')
    
    return render(request, 'inventory/product_import_excel.html')

@login_required
def product_import_confirm(request):
    """Confirm and process the Excel import with AI assistance"""
    if request.method == 'POST':
        column_mapping = request.session.get('excel_column_mapping', {})
        excel_data = request.session.get('excel_data', [])
        
        if not column_mapping or not excel_data:
            messages.error(request, 'No data to import. Please upload a file first.')
            return redirect('inventory:product_import_excel')
        
        # Get user preferences for AI auto-fill
        ai_auto_fill = request.POST.get('ai_auto_fill', 'false') == 'true'
        skip_duplicates = request.POST.get('skip_duplicates', 'false') == 'true'
        
        success_count = 0
        error_count = 0
        errors = []
        skipped_count = 0
        
        for index, row in enumerate(excel_data):
            try:
                # Extract data using column mapping
                product_data = extract_product_data(row, column_mapping)
                
                # AI auto-fill missing fields
                if ai_auto_fill:
                    product_data = ai_auto_fill_product_data(product_data)
                
                # Check for duplicates
                sku = product_data.get('sku', '').strip()
                if not sku:
                    errors.append(f"Row {index + 2}: SKU is required")
                    error_count += 1
                    continue
                
                if Product.objects.filter(sku=sku).exists():
                    if skip_duplicates:
                        skipped_count += 1
                        continue
                    else:
                        errors.append(f"Row {index + 2}: Product with SKU '{sku}' already exists")
                        error_count += 1
                        continue
                
                # Create or get category
                category_name = product_data.get('category', 'Uncategorized').strip()
                category, created = Category.objects.get_or_create(
                    name=category_name,
                    defaults={'description': f'AI-imported category: {category_name}'}
                )
                
                # Create product
                product = Product.objects.create(
                    name=product_data.get('name', 'Unnamed Product').strip(),
                    sku=sku,
                    category=category,
                    unit_price=float(product_data.get('unit_price', 0)),
                    cost_price=float(product_data.get('cost_price', 0)),
                    reorder_level=int(product_data.get('reorder_level', 10)),
                    description=product_data.get('description', '').strip(),
                    barcode=product_data.get('barcode', '').strip(),
                    created_by=request.user
                )
                
                success_count += 1
                
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
                error_count += 1
        
        # Clear session data
        if 'excel_column_mapping' in request.session:
            del request.session['excel_column_mapping']
        if 'excel_data' in request.session:
            del request.session['excel_data']
        
        # Show results
        if success_count > 0:
            messages.success(request, f'Successfully imported {success_count} products!')
        
        if skipped_count > 0:
            messages.info(request, f'Skipped {skipped_count} duplicate products.')
        
        if error_count > 0:
            messages.warning(request, f'Failed to import {error_count} products. Check the errors below.')
            for error in errors[:10]:
                messages.error(request, error)
            if len(errors) > 10:
                messages.error(request, f'... and {len(errors) - 10} more errors.')
        
        return redirect('inventory:product_list')
    
    return redirect('inventory:product_import_excel')

def ai_detect_columns(columns):
    """AI-powered column detection and mapping"""
    # Define possible column variations
    column_variations = {
        'name': ['name', 'product name', 'product_name', 'title', 'product', 'item name', 'item_name'],
        'sku': ['sku', 'stock keeping unit', 'product code', 'product_code', 'code', 'item code', 'item_code'],
        'category': ['category', 'product category', 'product_category', 'type', 'group', 'department'],
        'description': ['description', 'desc', 'details', 'product description', 'product_desc'],
        'barcode': ['barcode', 'bar code', 'upc', 'ean', 'product barcode'],
        'unit_price': ['unit price', 'unit_price', 'price', 'selling price', 'sale price', 'retail price'],
        'cost_price': ['cost price', 'cost_price', 'cost', 'purchase price', 'wholesale price'],
        'reorder_level': ['reorder level', 'reorder_level', 'min stock', 'min_stock', 'minimum stock', 'stock level']
    }
    
    mapping = {}
    detected_columns = set()
    
    # Convert columns to lowercase for matching
    columns_lower = [col.lower().strip() for col in columns]
    
    # Try exact matches first
    for field, variations in column_variations.items():
        for col, col_lower in zip(columns, columns_lower):
            if col_lower in variations and col not in detected_columns:
                mapping[field] = col
                detected_columns.add(col)
                break
    
    # Try partial matches for unmatched columns
    for col, col_lower in zip(columns, columns_lower):
        if col not in detected_columns:
            best_match = None
            best_score = 0
            
            for field, variations in column_variations.items():
                if field not in mapping:
                    for variation in variations:
                        # Calculate similarity score
                        score = calculate_similarity(col_lower, variation)
                        if score > best_score and score > 0.6:  # Threshold for matching
                            best_score = score
                            best_match = field
            
            if best_match:
                mapping[best_match] = col
                detected_columns.add(col)
    
    return mapping

def calculate_similarity(text1, text2):
    """Calculate similarity between two text strings"""
    # Simple similarity calculation
    words1 = set(text1.split())
    words2 = set(text2.split())
    
    if not words1 or not words2:
        return 0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union)

def extract_product_data(row, column_mapping):
    """Extract product data from row using column mapping"""
    data = {}
    
    for field, column in column_mapping.items():
        if column in row:
            value = row[column]
            # Handle NaN values
            if pd.isna(value):
                value = ''
            data[field] = str(value).strip()
        else:
            data[field] = ''
    
    return data

def ai_auto_fill_product_data(product_data):
    """AI-powered auto-fill for missing product data"""
    # Auto-generate SKU if missing
    if not product_data.get('sku'):
        name = product_data.get('name', 'Product')
        # Generate SKU from name
        sku = re.sub(r'[^A-Za-z0-9]', '', name.upper())[:8]
        if sku:
            # Add random suffix to ensure uniqueness
            import random
            sku += str(random.randint(100, 999))
            product_data['sku'] = sku
    
    # Auto-generate description if missing
    if not product_data.get('description') and product_data.get('name'):
        name = product_data.get('name')
        category = product_data.get('category', 'Product')
        product_data['description'] = f"{name} - {category} item"
    
    # Set default prices if missing
    if not product_data.get('unit_price') or float(product_data.get('unit_price', 0)) <= 0:
        product_data['unit_price'] = '9.99'
    
    if not product_data.get('cost_price') or float(product_data.get('cost_price', 0)) <= 0:
        # Set cost price as 70% of unit price
        unit_price = float(product_data.get('unit_price', 9.99))
        product_data['cost_price'] = str(round(unit_price * 0.7, 2))
    
    # Set default reorder level if missing
    if not product_data.get('reorder_level') or int(product_data.get('reorder_level', 0)) <= 0:
        product_data['reorder_level'] = '10'
    
    # Auto-categorize if missing
    if not product_data.get('category'):
        name = product_data.get('name', '').lower()
        category = ai_categorize_product(name)
        product_data['category'] = category
    
    return product_data

def ai_categorize_product(product_name):
    """AI-powered product categorization"""
    name_lower = product_name.lower()
    
    # Simple keyword-based categorization
    categories = {
        'Electronics': ['phone', 'laptop', 'computer', 'electronic', 'tech', 'device', 'gadget'],
        'Clothing': ['shirt', 'pants', 'dress', 'shoes', 'clothing', 'apparel', 'fashion'],
        'Books': ['book', 'novel', 'textbook', 'magazine', 'publication'],
        'Home & Garden': ['furniture', 'garden', 'home', 'kitchen', 'decor'],
        'Sports': ['sport', 'fitness', 'exercise', 'athletic', 'gym'],
        'Food & Beverages': ['food', 'drink', 'beverage', 'snack', 'grocery'],
        'Health & Beauty': ['beauty', 'health', 'cosmetic', 'personal care'],
        'Toys & Games': ['toy', 'game', 'play', 'entertainment'],
        'Automotive': ['car', 'auto', 'vehicle', 'automotive', 'motor'],
        'Office Supplies': ['office', 'supply', 'stationery', 'paper', 'pen']
    }
    
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in name_lower:
                return category
    
    return 'General'

@login_required
def product_download_template(request):
    """Download Excel template for product import"""
    # Create a new workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Products Template"
    
    # Define headers
    headers = [
        'Name', 'SKU', 'Category', 'Description', 'Barcode', 
        'Unit Price', 'Cost Price', 'Reorder Level'
    ]
    
    # Style for headers
    header_font = Font(bold=True)
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    # Add headers
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    # Add sample data
    sample_data = [
        ['Sample Product 1', 'SKU001', 'Electronics', 'Sample description', '123456789', 99.99, 75.00, 10],
        ['Sample Product 2', 'SKU002', 'Clothing', 'Another sample', '987654321', 29.99, 20.00, 5],
    ]
    
    for row, data in enumerate(sample_data, 2):
        for col, value in enumerate(data, 1):
            ws.cell(row=row, column=col, value=value)
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Create response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="products_import_template.xlsx"'
    
    # Save to response
    wb.save(response)
    return response

@login_required
def product_export_excel(request):
    """Export products to Excel file"""
    products = Product.objects.filter(is_active=True).select_related('category')
    
    # Create DataFrame
    data = []
    for product in products:
        data.append({
            'Name': product.name,
            'SKU': product.sku,
            'Category': product.category.name,
            'Description': product.description or '',
            'Barcode': product.barcode or '',
            'Unit Price': float(product.unit_price),
            'Cost Price': float(product.cost_price),
            'Reorder Level': product.reorder_level,
            'Current Stock': product.current_stock,
            'Stock Value': float(product.stock_value),
            'Created At': product.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel file in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Products', index=False)
    
    output.seek(0)
    
    # Create response
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="products_export.xlsx"'
    
    return response
