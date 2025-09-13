from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.contrib.auth import login
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q

from .models import CustomUser
from .forms import CustomUserCreationForm, CustomUserChangeForm

def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile(request):
    """User profile view"""
    return render(request, 'users/profile.html')

@login_required
def profile_edit(request):
    """Edit user profile"""
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = CustomUserChangeForm(instance=request.user)
    
    return render(request, 'users/profile_edit.html', {'form': form})

@login_required
def user_list(request):
    """List all users (admin only)"""
    if not request.user.is_admin():
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')
    
    users = CustomUser.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # Role filter
    role_filter = request.GET.get('role', '')
    if role_filter:
        users = users.filter(role=role_filter)
    
    # Pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'role_filter': role_filter,
    }
    
    return render(request, 'users/user_list.html', context)

@login_required
def user_add(request):
    """Add new user (admin only)"""
    if not request.user.is_admin():
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully!')
            return redirect('users:user_list')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'users/user_form.html', {'form': form, 'title': 'Add User'})

@login_required
def user_detail(request, pk):
    """View user details (admin only)"""
    if not request.user.is_admin():
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')
    
    user = get_object_or_404(CustomUser, pk=pk)
    return render(request, 'users/user_detail.html', {'user_detail': user})

@login_required
def user_edit(request, pk):
    """Edit user (admin only)"""
    if not request.user.is_admin():
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')
    
    user = get_object_or_404(CustomUser, pk=pk)
    
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'User updated successfully!')
            return redirect('users:user_detail', pk=pk)
    else:
        form = CustomUserChangeForm(instance=user)
    
    return render(request, 'users/user_form.html', {
        'form': form, 
        'title': 'Edit User',
        'user_detail': user
    })

@login_required
def user_delete(request, pk):
    """Delete user (admin only)"""
    if not request.user.is_admin():
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')
    
    user = get_object_or_404(CustomUser, pk=pk)
    
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'User deleted successfully!')
        return redirect('users:user_list')
    
    return render(request, 'users/user_confirm_delete.html', {'user_detail': user})

# API Views
@login_required
def user_api_list(request):
    """API endpoint for user list"""
    if not request.user.is_admin():
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    users = CustomUser.objects.all()
    data = [{
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
        'is_active': user.is_active,
    } for user in users]
    
    return JsonResponse({'users': data})

@login_required
def user_api_detail(request, pk):
    """API endpoint for user detail"""
    if not request.user.is_admin():
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    user = get_object_or_404(CustomUser, pk=pk)
    data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
        'phone_number': user.phone_number,
        'address': user.address,
        'is_active': user.is_active,
        'date_joined': user.date_joined.isoformat(),
    }
    
    return JsonResponse(data)
