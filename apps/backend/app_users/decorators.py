from functools import wraps
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages


def permission_required(permission_codename, login_url=None, raise_exception=False):
    """
    Decorator for views that checks whether a user has a particular permission.
    
    Args:
        permission_codename: The codename of the permission required
        login_url: The URL to redirect to if the user is not logged in
        raise_exception: If True, raise a 403 error instead of redirecting
    
    Usage:
        @permission_required('view_patient')
        def view_patient(request, patient_id):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if raise_exception:
                    return HttpResponseForbidden("You must be logged in to access this page.")
                return redirect(login_url or reverse('login'))
            
            if request.user.has_permission(permission_codename):
                return view_func(request, *args, **kwargs)
            
            if raise_exception:
                return HttpResponseForbidden("You don't have permission to access this page.")
            
            messages.error(request, "You don't have permission to access this page.")
            return redirect(request.META.get('HTTP_REFERER', '/'))
        
        return _wrapped_view
    
    return decorator


def role_required(role_name, login_url=None, raise_exception=False):
    """
    Decorator for views that checks whether a user has a particular role.
    
    Args:
        role_name: The name of the role required
        login_url: The URL to redirect to if the user is not logged in
        raise_exception: If True, raise a 403 error instead of redirecting
    
    Usage:
        @role_required('doctor')
        def doctor_dashboard(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if raise_exception:
                    return HttpResponseForbidden("You must be logged in to access this page.")
                return redirect(login_url or reverse('login'))
            
            if request.user.has_role(role_name):
                return view_func(request, *args, **kwargs)
            
            if raise_exception:
                return HttpResponseForbidden("You don't have the required role to access this page.")
            
            messages.error(request, "You don't have the required role to access this page.")
            return redirect(request.META.get('HTTP_REFERER', '/'))
        
        return _wrapped_view
    
    return decorator


def superuser_required(login_url=None, raise_exception=False):
    """
    Decorator for views that checks whether a user is a superuser.
    
    Args:
        login_url: The URL to redirect to if the user is not logged in
        raise_exception: If True, raise a 403 error instead of redirecting
    
    Usage:
        @superuser_required
        def admin_dashboard(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if raise_exception:
                    return HttpResponseForbidden("You must be logged in to access this page.")
                return redirect(login_url or reverse('login'))
            
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            
            if raise_exception:
                return HttpResponseForbidden("You must be a superuser to access this page.")
            
            messages.error(request, "You must be a superuser to access this page.")
            return redirect(request.META.get('HTTP_REFERER', '/'))
        
        return _wrapped_view
    
    return decorator 