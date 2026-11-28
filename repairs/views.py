from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q

from .models import MaintenanceRequest, MaintenanceStaff
from hostel.models import Student, Room, RoomAllocation
from core.decorators import role_required


# Check Student Role
def is_student_user(user):
    return (
        not user.is_superuser
        and getattr(
            getattr(user, "profile", None),
            "role",
            ""
        ) == "Student"
    )


# Get Logged-in Student
def get_student_record(user):
    return Student.objects.filter(user=user).first()


# Repairs Dashboard
@role_required("Admin", "Staff", "Student")
def repairs_dashboard(request):

    is_student = is_student_user(request.user)

    repair_requests = MaintenanceRequest.objects.all()

    student = None
    allocation = None

    if is_student:

        student = get_student_record(request.user)

        repair_requests = repair_requests.filter(
            student__user=request.user
        )

        if student:
            allocation = RoomAllocation.objects.filter(
                student=student,
                active=True
            ).select_related(
                "room",
                "room__building"
            ).first()

    context = {
        "is_student": is_student,
        "student": student,
        "allocation": allocation,

        "request_count": repair_requests.count(),

        "staff_count": (
            0 if is_student
            else MaintenanceStaff.objects.count()
        ),

        "pending_count": repair_requests.filter(
            status="Pending"
        ).count(),

        "in_progress_count": repair_requests.filter(
            status="In Progress"
        ).count(),

        "completed_count": repair_requests.filter(
            status="Completed"
        ).count(),

        "recent_requests": repair_requests.order_by(
            "-created_at"
        )[:5],
    }

    return render(
        request,
        "repairs/dashboard.html",
        context
    )


# Repair Requests - Search and Filters
@role_required("Admin", "Staff", "Student")
def request_list(request):

    is_student = is_student_user(request.user)

    search_query = request.GET.get("search", "").strip()
    selected_category = request.GET.get("category", "").strip()
    selected_status = request.GET.get("status", "").strip()
    selected_staff = request.GET.get("staff", "").strip()

    requests = MaintenanceRequest.objects.select_related(
        "student",
        "room",
        "room__building",
        "assigned_staff"
    ).order_by("-id")

    # Students can only view their own complaints
    if is_student:

        requests = requests.filter(
            student__user=request.user
        )

        selected_staff = ""

    if search_query:

        requests = requests.filter(
            Q(student__full_name__icontains=search_query) |
            Q(student__student_id__icontains=search_query) |
            Q(room__room_number__icontains=search_query) |
            Q(room__building__name__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(assigned_staff__name__icontains=search_query)
        )

    if selected_category:

        requests = requests.filter(
            category__iexact=selected_category
        )

    if selected_status:

        requests = requests.filter(
            status__iexact=selected_status
        )

    if not is_student:

        if selected_staff == "unassigned":

            requests = requests.filter(
                assigned_staff__isnull=True
            )

        elif selected_staff:

            if selected_staff.isdecimal():

                requests = requests.filter(
                    assigned_staff_id=selected_staff
                )

            else:

                requests = requests.none()

    context = {
        "is_student": is_student,
        "requests": requests,
        "categories": MaintenanceRequest.CATEGORY_CHOICES,
        "statuses": MaintenanceRequest.STATUS_CHOICES,

        "staff_members": (
            MaintenanceStaff.objects.none()
            if is_student
            else MaintenanceStaff.objects.all().order_by("name")
        ),

        "search_query": search_query,
        "selected_category": selected_category,
        "selected_status": selected_status,
        "selected_staff": selected_staff,
        "filtered_count": requests.count(),
    }

    return render(
        request,
        "repairs/request_list.html",
        context
    )


# Add Repair Request
@role_required("Admin", "Staff", "Student")
def add_request(request):

    is_student = is_student_user(request.user)

    student = None
    allocation = None

    if is_student:

        student = get_student_record(request.user)

        if not student:

            messages.error(
                request,
                "Your account is not linked to a student record. "
                "Please contact the administrator."
            )

            return redirect("repairs_dashboard")

        allocations = RoomAllocation.objects.filter(
            student=student,
            active=True
        ).select_related(
            "room",
            "room__building"
        )

        if allocations.count() != 1:

            messages.error(
                request,
                "You must have exactly one active room allocation. "
                "Please contact the administrator."
            )

            return redirect("repairs_dashboard")

        allocation = allocations.first()

        students = Student.objects.filter(id=student.id)

        rooms = Room.objects.filter(
            id=allocation.room_id
        ).select_related("building")

        staff_members = MaintenanceStaff.objects.none()

    else:

        students = Student.objects.all().order_by(
            "full_name"
        )

        rooms = Room.objects.select_related(
            "building"
        ).order_by(
            "building__name",
            "room_number"
        )

        staff_members = MaintenanceStaff.objects.all().order_by(
            "name"
        )

    context = {
        "is_student": is_student,
        "student": student,
        "allocation": allocation,
        "students": students,
        "rooms": rooms,
        "staff_members": staff_members,
        "categories": MaintenanceRequest.CATEGORY_CHOICES,
    }

    if request.method == "POST":

        category = request.POST.get(
            "category", ""
        ).strip()

        description = request.POST.get(
            "description", ""
        ).strip()

        if not category or not description:

            messages.error(
                request,
                "Please select a category and enter the problem description."
            )

            return render(
                request,
                "repairs/add_request.html",
                context
            )

        if category not in dict(
            MaintenanceRequest.CATEGORY_CHOICES
        ):

            messages.error(
                request,
                "Please select a valid category."
            )

            return render(
                request,
                "repairs/add_request.html",
                context
            )

        assigned_staff = None

        if is_student:

            # Automatically use the student's allocated room
            room = allocation.room

        else:

            student_id = request.POST.get("student", "")
            room_id = request.POST.get("room", "")
            staff_id = request.POST.get("assigned_staff", "")

            if not student_id.isdecimal() or not room_id.isdecimal():

                messages.error(
                    request,
                    "Please select a valid student and room."
                )

                return render(
                    request,
                    "repairs/add_request.html",
                    context
                )

            student = get_object_or_404(
                Student,
                id=student_id
            )

            room = get_object_or_404(
                Room,
                id=room_id
            )

            if staff_id:

                if not staff_id.isdecimal():

                    messages.error(
                        request,
                        "Please select valid maintenance staff."
                    )

                    return render(
                        request,
                        "repairs/add_request.html",
                        context
                    )

                assigned_staff = get_object_or_404(
                    MaintenanceStaff,
                    id=staff_id
                )

        MaintenanceRequest.objects.create(
            student=student,
            room=room,
            category=category,
            description=description,
            assigned_staff=assigned_staff,
            status="Pending",
        )

        if is_student:

            messages.success(
                request,
                "Your complaint has been submitted successfully!"
            )

        else:

            messages.success(
                request,
                "Repair request added successfully!"
            )

        return redirect("request_list")

    return render(
        request,
        "repairs/add_request.html",
        context
    )


# Edit Repair Request
@role_required("Admin", "Staff")
def edit_request(request, request_id):

    maintenance_request = get_object_or_404(
        MaintenanceRequest,
        id=request_id
    )

    students = Student.objects.all().order_by(
        "full_name"
    )

    rooms = Room.objects.select_related(
        "building"
    ).order_by(
        "building__name",
        "room_number"
    )

    staff_members = MaintenanceStaff.objects.all().order_by(
        "name"
    )

    context = {
        "maintenance_request": maintenance_request,
        "students": students,
        "rooms": rooms,
        "staff_members": staff_members,
        "categories": MaintenanceRequest.CATEGORY_CHOICES,
        "statuses": MaintenanceRequest.STATUS_CHOICES,
    }

    if request.method == "POST":

        student_id = request.POST.get("student", "")
        room_id = request.POST.get("room", "")
        category = request.POST.get("category", "").strip()
        description = request.POST.get("description", "").strip()
        staff_id = request.POST.get("assigned_staff", "")

        status = request.POST.get(
            "status",
            maintenance_request.status
        )

        if (
            not student_id.isdecimal()
            or not room_id.isdecimal()
            or not category
            or not description
        ):

            messages.error(
                request,
                "Please fill in all required fields."
            )

            return render(
                request,
                "repairs/edit_request.html",
                context
            )

        if category not in dict(
            MaintenanceRequest.CATEGORY_CHOICES
        ):

            messages.error(
                request,
                "Please select a valid category."
            )

            return render(
                request,
                "repairs/edit_request.html",
                context
            )

        if status not in dict(
            MaintenanceRequest.STATUS_CHOICES
        ):

            messages.error(
                request,
                "Please select a valid status."
            )

            return render(
                request,
                "repairs/edit_request.html",
                context
            )

        maintenance_request.student = get_object_or_404(
            Student,
            id=student_id
        )

        maintenance_request.room = get_object_or_404(
            Room,
            id=room_id
        )

        maintenance_request.category = category
        maintenance_request.description = description
        maintenance_request.status = status

        if staff_id:

            if not staff_id.isdecimal():

                messages.error(
                    request,
                    "Please select valid maintenance staff."
                )

                return render(
                    request,
                    "repairs/edit_request.html",
                    context
                )

            maintenance_request.assigned_staff = get_object_or_404(
                MaintenanceStaff,
                id=staff_id
            )

        else:

            maintenance_request.assigned_staff = None

        maintenance_request.save()

        messages.success(
            request,
            "Repair request updated successfully!"
        )

        return redirect("request_list")

    return render(
        request,
        "repairs/edit_request.html",
        context
    )


# Delete Repair Request
@role_required("Admin")
def delete_request(request, request_id):

    maintenance_request = get_object_or_404(
        MaintenanceRequest,
        id=request_id
    )

    if request.method == "POST":

        maintenance_request.delete()

        messages.success(
            request,
            "Repair request deleted successfully!"
        )

    return redirect("request_list")


# =========================
# MAINTENANCE REQUEST DETAILS
# =========================

@role_required("Admin", "Staff", "Student")
def request_detail(request, request_id):

    is_student = is_student_user(request.user)

    records = MaintenanceRequest.objects.select_related(
        "student",
        "room",
        "room__building",
        "assigned_staff"
    )

    if is_student:
        records = records.filter(
            student__user=request.user
        )

    maintenance_request = get_object_or_404(
        records,
        id=request_id
    )

    context = {
        "item": maintenance_request,
        "student": maintenance_request.student,
        "room": maintenance_request.room,
        "building": maintenance_request.room.building,
        "assigned_staff": maintenance_request.assigned_staff,
        "is_student": is_student,
        "can_edit": not is_student,
        "can_delete": request.user.is_superuser,
    }

    return render(
        request,
        "repairs/request_detail.html",
        context
    )
