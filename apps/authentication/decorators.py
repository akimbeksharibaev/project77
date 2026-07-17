from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def require_role(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('authentication:login')
            if request.user.role not in roles:
                messages.error(request, "You don't have permission to do that.")
                return redirect('certificates:dashboard')
            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator
