import json

from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import (
    ensure_csrf_cookie,
    csrf_protect,
)
from django.views.decorators.http import (
    require_GET,
    require_POST,
)
from django.views.decorators.cache import never_cache


@never_cache
@ensure_csrf_cookie
@require_GET
def csrf_token(request):
    return JsonResponse({
        "message": "CSRF cookie initialized"
    })


@never_cache
@csrf_protect
@require_POST
def react_login(request):

    try:
        data = json.loads(request.body)

        if not isinstance(data, dict):
            raise ValueError

    except (ValueError, UnicodeDecodeError):
        return JsonResponse({
            "error": "Invalid request data."
        }, status=400)

    username = data.get("username", "")
    password = data.get("password", "")

    if not isinstance(username, str) or not isinstance(password, str):
        return JsonResponse({
            "error": "Invalid credentials."
        }, status=400)

    username = username.strip()

    if not username or not password:
        return JsonResponse({
            "error": "Username and password are required."
        }, status=400)

    user = authenticate(
        request,
        username=username,
        password=password
    )

    if user is None:
        return JsonResponse({
            "error": "Invalid username or password."
        }, status=401)

    profile = getattr(user, "profile", None)

    if user.is_superuser:
        role = "Admin"
        department = None

    elif profile and profile.role in ["Staff", "Student"]:
        role = profile.role
        department = profile.department

    else:
        return JsonResponse({
            "error": "Your account is not authorized."
        }, status=403)

    login(request, user)

    return JsonResponse({
        "message": "Login successful.",
        "user": {
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "role": role,
            "department": department,
            "is_superuser": user.is_superuser
        }
    })


@never_cache
@csrf_protect
@require_POST
def react_logout(request):

    logout(request)

    return JsonResponse({
        "message": "Logout successful."
    })