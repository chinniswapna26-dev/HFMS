from .models import Notification, AuditLog


def notification_count(request):

    count = 0
    recent_audit_logs = []

    if request.user.is_authenticated:

        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()

        if request.user.is_superuser:

            recent_audit_logs = (
                AuditLog.objects
                .select_related("user")
                .order_by("-created_at", "-id")[:5]
            )

    return {
        "unread_notification_count": count,
        "recent_audit_logs": recent_audit_logs,
    }
