
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def role_required(*allowed_roles):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user

            # A superuser is always treated as an Admin.
            if user.is_superuser:
                role = "Admin"
            else:
                try:
                    role = user.profile.role
                except Exception:
                    messages.error(
                        request,
                        "Your account has no assigned role.",
                    )
                    return redirect("dashboard")

            if role not in allowed_roles:
                messages.error(
                    request,
                    "You do not have permission to access this page.",
                )
                return redirect("dashboard")

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
