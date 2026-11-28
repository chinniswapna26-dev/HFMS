from datetime import date as calendar_date

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q

from .models import VisitorLog, SecurityIncident
from hostel.models import Student
from core.decorators import role_required


# Security Dashboard
@role_required("Admin", "Staff")
def security_dashboard(request):
    context = {
        "visitor_count": VisitorLog.objects.count(),
        "incident_count": SecurityIncident.objects.count(),
    }

    return render(request, "security/dashboard.html", context)


# Visitor Records - Search and Filters
@role_required("Admin", "Staff")
def visitor_list(request):

    search_query = request.GET.get("search", "").strip()
    selected_date = request.GET.get("date", "").strip()
    selected_status = request.GET.get("status", "").strip()

    visitors = VisitorLog.objects.select_related(
        "student_host"
    ).all().order_by("-id")

    # Search visitor records
    if search_query:
        visitors = visitors.filter(
            Q(visitor_name__icontains=search_query) |
            Q(visitor_phone__icontains=search_query) |
            Q(student_host__full_name__icontains=search_query) |
            Q(student_host__student_id__icontains=search_query) |
            Q(purpose__icontains=search_query)
        )

    # Filter by entry date
    if selected_date:
        try:
            filter_date = calendar_date.fromisoformat(
                selected_date
            )

            visitors = visitors.filter(
                entry_time__date=filter_date
            )

        except ValueError:
            visitors = visitors.none()

    # Filter by visitor status
    if selected_status == "inside":
        visitors = visitors.filter(
            exit_time__isnull=True
        )

    elif selected_status == "checked_out":
        visitors = visitors.filter(
            exit_time__isnull=False
        )

    context = {
        "visitors": visitors,
        "search_query": search_query,
        "selected_date": selected_date,
        "selected_status": selected_status,
        "filtered_count": visitors.count(),
    }

    return render(
        request,
        "security/visitor_list.html",
        context
    )


# Add Visitor
@role_required("Admin", "Staff")
def add_visitor(request):

    students = Student.objects.all().order_by("full_name")

    if request.method == "POST":

        visitor_name = request.POST.get(
            "visitor_name", ""
        ).strip()

        visitor_phone = request.POST.get(
            "visitor_phone", ""
        ).strip()

        student_host_id = request.POST.get("student_host")

        purpose = request.POST.get(
            "purpose", ""
        ).strip()

        if not visitor_name or not visitor_phone or not purpose:

            messages.error(
                request,
                "Please fill in all required fields."
            )

            return render(
                request,
                "security/add_visitor.html",
                {"students": students}
            )

        student_host = None

        if student_host_id:
            student_host = get_object_or_404(
                Student,
                id=student_host_id
            )

        VisitorLog.objects.create(
            visitor_name=visitor_name,
            visitor_phone=visitor_phone,
            student_host=student_host,
            purpose=purpose,
        )

        messages.success(
            request,
            "Visitor added successfully!"
        )

        return redirect("visitor_list")

    return render(
        request,
        "security/add_visitor.html",
        {"students": students}
    )


# Edit Visitor
@role_required("Admin", "Staff")
def edit_visitor(request, visitor_id):

    visitor = get_object_or_404(
        VisitorLog,
        id=visitor_id
    )

    students = Student.objects.all().order_by("full_name")

    if request.method == "POST":

        visitor_name = request.POST.get(
            "visitor_name", ""
        ).strip()

        visitor_phone = request.POST.get(
            "visitor_phone", ""
        ).strip()

        student_host_id = request.POST.get("student_host")

        purpose = request.POST.get(
            "purpose", ""
        ).strip()

        exit_time = request.POST.get(
            "exit_time", ""
        ).strip()

        if not visitor_name or not visitor_phone or not purpose:

            messages.error(
                request,
                "Please fill in all required fields."
            )

            return render(
                request,
                "security/edit_visitor.html",
                {
                    "visitor": visitor,
                    "students": students,
                }
            )

        visitor.visitor_name = visitor_name
        visitor.visitor_phone = visitor_phone
        visitor.purpose = purpose

        if student_host_id:

            visitor.student_host = get_object_or_404(
                Student,
                id=student_host_id
            )

        else:
            visitor.student_host = None

        if exit_time:

            try:

                parsed_exit_time = timezone.datetime.fromisoformat(
                    exit_time
                )

                if timezone.is_naive(visitor.entry_time):
                    if timezone.is_aware(parsed_exit_time):
                        parsed_exit_time = timezone.make_naive(
                            parsed_exit_time
                        )
                elif timezone.is_naive(parsed_exit_time):
                    parsed_exit_time = timezone.make_aware(
                        parsed_exit_time
                    )

                if parsed_exit_time < visitor.entry_time:

                    messages.error(
                        request,
                        "Exit time cannot be before entry time."
                    )

                    return render(
                        request,
                        "security/edit_visitor.html",
                        {
                            "visitor": visitor,
                            "students": students,
                        }
                    )

                visitor.exit_time = parsed_exit_time

            except ValueError:

                messages.error(
                    request,
                    "Please enter a valid exit date and time."
                )

                return render(
                    request,
                    "security/edit_visitor.html",
                    {
                        "visitor": visitor,
                        "students": students,
                    }
                )

        else:
            visitor.exit_time = None

        visitor.save()

        messages.success(
            request,
            "Visitor record updated successfully!"
        )

        return redirect("visitor_list")

    return render(
        request,
        "security/edit_visitor.html",
        {
            "visitor": visitor,
            "students": students,
        }
    )


# Delete Visitor
@role_required("Admin")
def delete_visitor(request, visitor_id):

    visitor = get_object_or_404(
        VisitorLog,
        id=visitor_id
    )

    if request.method == "POST":

        visitor.delete()

        messages.success(
            request,
            "Visitor record deleted successfully!"
        )

    return redirect("visitor_list")


# Security Incidents - Search and Filters
@role_required("Admin", "Staff")
def incident_list(request):

    search_query = request.GET.get(
        "search", ""
    ).strip()

    selected_incident_type = request.GET.get(
        "incident_type", ""
    ).strip()

    selected_status = request.GET.get(
        "status", ""
    ).strip()

    selected_date = request.GET.get(
        "date", ""
    ).strip()

    incidents = SecurityIncident.objects.all().order_by("-id")

    # Search incident records
    if search_query:

        search_filter = (
            Q(incident_type__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(status__icontains=search_query)
        )

        for value, label in SecurityIncident.INCIDENT_CHOICES:

            if search_query.lower() in label.lower():
                search_filter |= Q(incident_type=value)

        incidents = incidents.filter(search_filter)

    # Filter by incident type
    if selected_incident_type:

        incidents = incidents.filter(
            incident_type__iexact=selected_incident_type
        )

    # Filter by status
    if selected_status:

        incidents = incidents.filter(
            status__iexact=selected_status
        )

    # Filter by reported date
    if selected_date:

        try:

            filter_date = calendar_date.fromisoformat(
                selected_date
            )

            incidents = incidents.filter(
                reported_at__date=filter_date
            )

        except ValueError:
            incidents = incidents.none()

    # Available incident types
    incident_types = SecurityIncident.INCIDENT_CHOICES

    # Available statuses
    statuses = SecurityIncident.objects.exclude(
        status=""
    ).order_by(
        "status"
    ).values_list(
        "status",
        flat=True
    ).distinct()

    context = {
        "incidents": incidents,
        "incident_types": incident_types,
        "statuses": statuses,
        "search_query": search_query,
        "selected_incident_type": selected_incident_type,
        "selected_status": selected_status,
        "selected_date": selected_date,
        "filtered_count": incidents.count(),
    }

    return render(
        request,
        "security/incident_list.html",
        context
    )


# =========================
# VISITOR DETAILS
# =========================

@role_required("Admin", "Staff")
def visitor_detail(request, visitor_id):

    visitor = get_object_or_404(
        VisitorLog.objects.select_related("student_host"),
        id=visitor_id
    )

    context = {
        "visitor": visitor,
        "student": visitor.student_host,
        "is_inside": visitor.exit_time is None,
        "can_edit": True,
        "can_delete": request.user.is_superuser,
    }

    return render(
        request,
        "security/visitor_detail.html",
        context
    )



# =========================
# SECURITY INCIDENT DETAILS
# =========================

@role_required("Admin", "Staff")
def incident_detail(request, incident_id):

    incident = get_object_or_404(
        SecurityIncident,
        id=incident_id
    )

    context = {
        "incident": incident,
    }

    return render(
        request,
        "security/incident_detail.html",
        context
    )
