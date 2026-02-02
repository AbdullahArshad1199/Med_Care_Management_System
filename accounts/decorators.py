from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import UserProfile


def role_required(allowed_roles):
    """
    Decorator to check if user has required role(s).
    Requires authentication.
    
    Usage:
        @role_required(['admin'])
        @role_required(['admin', 'salesman'])
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped_view(request, *args, **kwargs):
            # Get or create user profile (safe for existing users)
            user_profile, created = UserProfile.objects.get_or_create(
                user=request.user,
                defaults={'role': 'admin'}
            )
            
            # Check if user's role is in allowed roles
            if user_profile.role not in allowed_roles:
                messages.error(request, "You don't have permission to access this page.")
                return redirect('sales:pos')
            
            return view_func(request, *args, **kwargs)
        return wrapped_view
    return decorator


def role_required_or_guest(allowed_roles):
    """
    Decorator that allows unauthenticated access OR authenticated users with proper roles.
    Useful for POS pages that allow guest access.
    
    Usage:
        @role_required_or_guest(['admin', 'salesman'])
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            # If user is not authenticated, allow access (guest)
            if not request.user.is_authenticated:
                return view_func(request, *args, **kwargs)
            
            # If authenticated, check role
            user_profile, created = UserProfile.objects.get_or_create(
                user=request.user,
                defaults={'role': 'admin'}
            )
            
            # Check if user's role is in allowed roles
            if user_profile.role not in allowed_roles:
                messages.error(request, "You don't have permission to access this page.")
                return redirect('sales:pos')
            
            return view_func(request, *args, **kwargs)
        return wrapped_view
    return decorator
