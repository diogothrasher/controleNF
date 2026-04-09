from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def _is_master_user(user):
    return getattr(user, "username", "").strip().lower() == "diogo"

def can_delete_records(user):
    return bool(getattr(user, "is_authenticated", False) and _is_master_user(user))


def require_roles(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                messages.error(request, "Faça login para acessar esta funcionalidade.")
                return redirect("login")
            if _is_master_user(user):
                return view_func(request, *args, **kwargs)
            if user.role not in roles and not user.is_superuser:
                messages.error(request, "Você não tem permissão para acessar esta área.")
                return redirect("dashboard")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator
