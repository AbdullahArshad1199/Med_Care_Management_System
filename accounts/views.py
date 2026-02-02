from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from accounts.decorators import role_required
from .forms import UserForm, UserEditForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('sales:pos')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('sales:pos')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('accounts:login')

@role_required(['admin'])
def user_list(request):
    """List all users"""
    users = User.objects.all().select_related('profile').order_by('-date_joined')
    
    # Search functionality
    query = request.GET.get('q')
    if query:
        users = users.filter(
            username__icontains=query
        ) | users.filter(
            email__icontains=query
        ) | users.filter(
            first_name__icontains=query
        ) | users.filter(
            last_name__icontains=query
        )
    
    return render(request, 'accounts/user_list.html', {'users': users, 'query': query})

@role_required(['admin'])
def user_create(request):
    """Create a new user"""
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"User '{form.cleaned_data['username']}' created successfully!")
            return redirect('accounts:user_list')
    else:
        form = UserForm()
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Add User'})

@role_required(['admin'])
def user_update(request, pk):
    """Update an existing user"""
    user = get_object_or_404(User, pk=pk)
    
    # Prevent users from editing themselves
    if user == request.user:
        messages.error(request, "You cannot edit your own account from here. Use Django admin or profile settings.")
        return redirect('accounts:user_list')
    
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f"User '{user.username}' updated successfully!")
            return redirect('accounts:user_list')
    else:
        form = UserEditForm(instance=user)
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Edit User', 'user_obj': user})

@role_required(['admin'])
def user_delete(request, pk):
    """Delete a user"""
    user = get_object_or_404(User, pk=pk)
    
    # Prevent users from deleting themselves
    if user == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect('accounts:user_list')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f"User '{username}' deleted successfully!")
        return redirect('accounts:user_list')
    
    return render(request, 'accounts/user_confirm_delete.html', {'user_obj': user})
