from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Notification, AuditLog


@login_required
def notification_list(request):

    notifications = Notification.objects.filter(
        user=request.user
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    paginator = Paginator(notifications, 10)

    context = {
        "notifications": paginator.get_page(
            request.GET.get("page")
        ),
        "unread_count": unread_count,
        "total_count": notifications.count(),
    }

    return render(
        request,
        "core/notifications.html",
        context
    )


@login_required
@require_POST
def mark_notification_read(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user,
    )

    notification.is_read = True
    notification.save(update_fields=["is_read"])

    return redirect("notification_list")


@login_required
@require_POST
def mark_all_notifications_read(request):

    Notification.objects.filter(
        user=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect("notification_list")


@login_required
def audit_log_list(request):

    if not request.user.is_superuser:
        raise PermissionDenied

    logs = AuditLog.objects.select_related("user")

    search = request.GET.get("search", "").strip()
    department = request.GET.get("department", "").strip()
    action = request.GET.get("action", "").strip()

    if search:

        logs = logs.filter(
            Q(user__username__icontains=search) |
            Q(description__icontains=search) |
            Q(model_name__icontains=search) |
            Q(object_id__icontains=search)
        )

    if department:
        logs = logs.filter(department=department)

    if action:
        logs = logs.filter(action=action)

    paginator = Paginator(logs, 20)

    context = {
        "logs": paginator.get_page(
            request.GET.get("page")
        ),
        "search": search,
        "selected_department": department,
        "selected_action": action,
        "departments": AuditLog.DEPARTMENT_CHOICES,
        "actions": AuditLog.ACTION_CHOICES,
        "total_logs": AuditLog.objects.count(),
        "filtered_count": logs.count(),
    }

    return render(
        request,
        "core/audit_logs.html",
        context
    )
