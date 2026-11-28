import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.db import transaction
from django.core.serializers.json import DjangoJSONEncoder
from django.views.decorators.http import require_POST

from .models import PrivacyRequest, Notification, AuditLog
from hostel.models import Student, RoomAllocation
from mess.models import MealRecord, MessFeedback
from repairs.models import MaintenanceRequest


@login_required
def privacy_dashboard(request):

    records = PrivacyRequest.objects.filter(
        user=request.user
    )

    return render(
        request,
        "core/privacy_dashboard.html",
        {
            "records": records,
            "total_count": records.count(),
            "pending_count": records.filter(
                status="Pending"
            ).count(),
            "completed_count": records.filter(
                status="Completed"
            ).count(),
            "request_types": PrivacyRequest.REQUEST_TYPES,
        }
    )


@login_required
@require_POST
def submit_privacy_request(request):

    request_type = request.POST.get(
        "request_type", ""
    ).strip()

    subject = request.POST.get(
        "subject", ""
    ).strip()

    description = request.POST.get(
        "description", ""
    ).strip()

    if request_type not in dict(PrivacyRequest.REQUEST_TYPES):
        messages.error(request, "Invalid request type.")
        return redirect("privacy_dashboard")

    if not subject or not description:
        messages.error(request, "Complete all fields.")
        return redirect("privacy_dashboard")

    if len(subject) > 150 or len(description) > 5000:
        messages.error(request, "Input is too long.")
        return redirect("privacy_dashboard")

    with transaction.atomic():

        record = PrivacyRequest.objects.create(
            user=request.user,
            request_type=request_type,
            subject=subject,
            description=description
        )

        Notification.objects.create(
            user=request.user,
            title="Privacy Request Submitted",
            message=f"Privacy request PR-{record.id} submitted successfully.",
            notification_type="Success"
        )

        AuditLog.objects.create(
            user=request.user,
            action="CREATE",
            department="Core",
            model_name="PrivacyRequest",
            object_id=str(record.id),
            description=f"Privacy request PR-{record.id} submitted."
        )

    messages.success(request, "Request submitted successfully.")

    return redirect("privacy_dashboard")


@login_required
@require_POST
def download_personal_data(request):

    user = request.user

    profile = getattr(user, "profile", None)

    student = Student.objects.filter(
        user=user
    ).first()

    data = {
        "account": {
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "date_joined": user.date_joined,
            "role": (
                "Admin" if user.is_superuser
                else getattr(profile, "role", None)
            ),
            "department": getattr(profile, "department", None),
        },
        "notifications": list(
            Notification.objects.filter(user=user).values(
                "title", "message", "is_read", "created_at"
            )
        ),
        "privacy_requests": list(
            PrivacyRequest.objects.filter(user=user).values(
                "request_type", "subject", "description",
                "status", "admin_response", "created_at"
            )
        ),
    }

    if student:

        data["student"] = {
            "student_id": student.student_id,
            "full_name": student.full_name,
            "email": student.email,
            "phone": student.phone,
            "course": student.course,
        }

        data["hostel_allocations"] = list(
            RoomAllocation.objects.filter(
                student=student
            ).values(
                "room__room_number",
                "room__building__name",
                "check_in",
                "check_out",
                "active"
            )
        )

        data["meal_attendance"] = list(
            MealRecord.objects.filter(
                student=student
            ).values(
                "date", "meal_type", "attended"
            )
        )

        data["mess_feedback"] = list(
            MessFeedback.objects.filter(
                student=student
            ).values(
                "rating", "comments"
            )
        )

        data["maintenance_requests"] = list(
            MaintenanceRequest.objects.filter(
                student=student
            ).values(
                "category", "description",
                "status", "created_at"
            )
        )

    AuditLog.objects.create(
        user=user,
        action="CREATE",
        department="Core",
        model_name="PersonalDataExport",
        object_id=str(user.id),
        description="User downloaded personal data."
    )

    response = HttpResponse(
        json.dumps(
            data,
            cls=DjangoJSONEncoder,
            indent=4,
            ensure_ascii=False
        ),
        content_type="application/json"
    )

    response["Content-Disposition"] = (
        'attachment; filename="HFMS_Personal_Data.json"'
    )

    response["Cache-Control"] = "no-store"

    return response


@login_required
def manage_privacy_requests(request):

    if not request.user.is_superuser:
        raise PermissionDenied

    records = PrivacyRequest.objects.select_related(
        "user", "reviewed_by"
    )

    status = request.GET.get("status", "").strip()

    if status:
        records = records.filter(status=status)

    return render(
        request,
        "core/manage_privacy_requests.html",
        {
            "records": records,
            "statuses": PrivacyRequest.STATUS_CHOICES,
            "selected_status": status,
            "total_count": PrivacyRequest.objects.count(),
            "pending_count": PrivacyRequest.objects.filter(
                status="Pending"
            ).count(),
        }
    )


@login_required
@require_POST
def review_privacy_request(request, request_id):

    if not request.user.is_superuser:
        raise PermissionDenied

    status = request.POST.get("status", "").strip()

    response = request.POST.get(
        "admin_response", ""
    ).strip()

    if status not in dict(PrivacyRequest.STATUS_CHOICES):
        messages.error(request, "Invalid status.")
        return redirect("manage_privacy_requests")

    if not response or len(response) > 5000:
        messages.error(request, "Enter a valid response.")
        return redirect("manage_privacy_requests")

    with transaction.atomic():

        record = get_object_or_404(
            PrivacyRequest.objects.select_for_update(),
            id=request_id
        )

        old_status = record.status

        record.status = status
        record.admin_response = response
        record.reviewed_by = request.user
        record.save()

        if record.user_id:

            Notification.objects.create(
                user_id=record.user_id,
                title="Privacy Request Updated",
                message=f"Privacy request PR-{record.id} is now {status}.",
                notification_type="Info"
            )

        AuditLog.objects.create(
            user=request.user,
            action="STATUS_CHANGE" if old_status != status else "UPDATE",
            department="Core",
            model_name="PrivacyRequest",
            object_id=str(record.id),
            description=f"Privacy request PR-{record.id}: {old_status} to {status}."
        )

    messages.success(request, "Request updated successfully.")

    return redirect("manage_privacy_requests")
