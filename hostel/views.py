from datetime import date

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db import transaction, models
from django.core.paginator import Paginator

from .models import Student, HostelBuilding, Room, RoomAllocation
from core.decorators import role_required


# =========================
# PHONE NUMBER VALIDATION
# =========================

def is_valid_phone(phone):

    phone = phone.strip()

    if not phone:
        return False

    if phone.startswith("+"):
        phone = phone[1:]

    phone = phone.replace(" ", "").replace("-", "")

    return phone.isdigit() and 10 <= len(phone) <= 15


# =========================
# STUDENT ROLE CHECK
# =========================

def is_student_user(user):

    return (
        not user.is_superuser
        and getattr(
            getattr(user, "profile", None),
            "role",
            ""
        ) == "Student"
    )


# =========================
# HOSTEL DASHBOARD
# =========================

@role_required("Admin", "Student", "Staff")
def hostel_dashboard(request):

    # =========================
    # STUDENT DASHBOARD
    # =========================

    if is_student_user(request.user):

        student = Student.objects.filter(
            user=request.user
        ).first()

        allocation = None

        allocation_history = RoomAllocation.objects.none()

        multiple_allocations = False

        if student:

            active_allocations = (
                RoomAllocation.objects.filter(
                    student=student,
                    active=True
                )
                .select_related(
                    "room",
                    "room__building"
                )
                .order_by("-check_in", "-id")
            )

            active_count = active_allocations.count()

            if active_count == 1:

                allocation = active_allocations.first()

            elif active_count > 1:

                multiple_allocations = True

            allocation_history = (
                RoomAllocation.objects.filter(
                    student=student,
                    active=False
                )
                .select_related(
                    "room",
                    "room__building"
                )
                .order_by("-check_in", "-id")
            )

        context = {

            "is_student": True,

            "student": student,

            "allocation": allocation,

            "allocation_history": allocation_history,

            "multiple_allocations": multiple_allocations,

            "can_view_students": False,

        }

        return render(
            request,
            "hostel/dashboard.html",
            context
        )

    # =========================
    # ADMIN AND STAFF DASHBOARD
    # =========================

    search_query = request.GET.get(
        "search", ""
    ).strip()

    selected_course = request.GET.get(
        "course", ""
    ).strip()

    can_view_students = (
        request.user.is_superuser
        or getattr(
            getattr(request.user, "profile", None),
            "role",
            ""
        ) in {"Admin", "Staff"}
    )

    students = Student.objects.none()

    courses = []

    if can_view_students:

        students = Student.objects.all().order_by(
            "student_id"
        )

        # Search student records

        if search_query:

            students = students.filter(
                models.Q(student_id__icontains=search_query)
                | models.Q(full_name__icontains=search_query)
                | models.Q(email__icontains=search_query)
                | models.Q(phone__icontains=search_query)
                | models.Q(course__icontains=search_query)
            )

        # Filter students by course

        if selected_course:

            students = students.filter(
                course__iexact=selected_course
            )

        # Get available courses

        courses = (
            Student.objects.exclude(course="")
            .order_by("course")
            .values_list("course", flat=True)
            .distinct()
        )

    # Pagination

    paginator = Paginator(students, 10)

    page_number = request.GET.get("page")

    students_page = paginator.get_page(page_number)

    context = {

        "is_student": False,

        "student_count":
            Student.objects.count(),

        "building_count":
            HostelBuilding.objects.count(),

        "room_count":
            Room.objects.count(),

        "allocation_count":
            RoomAllocation.objects.filter(
                active=True
            ).count(),

        "students": students_page,

        "search_query": search_query,

        "selected_course": selected_course,

        "courses": courses,

        "filtered_count": paginator.count,

        "can_view_students": can_view_students,

    }

    return render(
        request,
        "hostel/dashboard.html",
        context
    )


# =========================
# ADD STUDENT
# =========================

@role_required("Admin")
def add_student(request):

    if request.method == "POST":

        student_id = request.POST.get(
            "student_id", ""
        ).strip()

        full_name = request.POST.get(
            "full_name", ""
        ).strip()

        email = request.POST.get(
            "email", ""
        ).strip()

        phone = request.POST.get(
            "phone", ""
        ).strip()

        course = request.POST.get(
            "course", ""
        ).strip()

        if not all([
            student_id,
            full_name,
            email,
            phone,
            course
        ]):

            messages.error(
                request,
                "Please fill in all fields."
            )

        elif Student.objects.filter(
            student_id=student_id
        ).exists():

            messages.error(
                request,
                "This Student ID is already registered."
            )

        elif Student.objects.filter(
            email__iexact=email
        ).exists():

            messages.error(
                request,
                "This email address is already registered."
            )

        elif not is_valid_phone(phone):

            messages.error(
                request,
                "Enter a valid phone number with 10 to 15 digits. "
                "You may use a leading +, spaces, or hyphens."
            )

        else:

            Student.objects.create(
                student_id=student_id,
                full_name=full_name,
                email=email,
                phone=phone,
                course=course,
            )

            messages.success(
                request,
                "Student registered successfully!"
            )

            return redirect("hostel_dashboard")

    return render(
        request,
        "hostel/add_student.html"
    )


# =========================
# EDIT STUDENT
# =========================

@role_required("Admin")
def edit_student(request, student_id):

    student = get_object_or_404(
        Student,
        id=student_id
    )

    if request.method == "POST":

        new_id = request.POST.get(
            "student_id", ""
        ).strip()

        full_name = request.POST.get(
            "full_name", ""
        ).strip()

        email = request.POST.get(
            "email", ""
        ).strip()

        phone = request.POST.get(
            "phone", ""
        ).strip()

        course = request.POST.get(
            "course", ""
        ).strip()

        if not all([
            new_id,
            full_name,
            email,
            phone,
            course
        ]):

            messages.error(
                request,
                "Please fill in all fields."
            )

        elif Student.objects.filter(
            student_id=new_id
        ).exclude(id=student.id).exists():

            messages.error(
                request,
                "This Student ID is already registered."
            )

        elif Student.objects.filter(
            email__iexact=email
        ).exclude(id=student.id).exists():

            messages.error(
                request,
                "This email address is already registered."
            )

        elif not is_valid_phone(phone):

            messages.error(
                request,
                "Enter a valid phone number with 10 to 15 digits. "
                "You may use a leading +, spaces, or hyphens."
            )

        else:

            student.student_id = new_id
            student.full_name = full_name
            student.email = email
            student.phone = phone
            student.course = course

            student.save()

            messages.success(
                request,
                "Student updated successfully!"
            )

            return redirect("hostel_dashboard")

    return render(
        request,
        "hostel/edit_student.html",
        {"student": student},
    )


# =========================
# DELETE STUDENT
# =========================

@role_required("Admin")
def delete_student(request, student_id):

    student = get_object_or_404(
        Student,
        id=student_id
    )

    if request.method == "POST":

        try:

            student.delete()

            messages.success(
                request,
                "Student deleted successfully!"
            )

        except Exception:

            messages.error(
                request,
                "Cannot delete this student because allocation records exist.",
            )

        return redirect("hostel_dashboard")

    return render(
        request,
        "hostel/delete_student.html",
        {"student": student},
    )


# =========================
# ROOM LIST AND AVAILABILITY
# ADMIN AND STAFF ONLY
# =========================

@role_required("Admin", "Staff")
def room_list(request):

    search_query = request.GET.get(
        "search", ""
    ).strip()

    selected_building = request.GET.get(
        "building", ""
    ).strip()

    selected_room_type = request.GET.get(
        "room_type", ""
    ).strip()

    selected_availability = request.GET.get(
        "availability", ""
    ).strip()

    rooms = Room.objects.select_related(
        "building"
    ).order_by(
        "building__name",
        "room_number"
    )

    # Search by room number or building name

    if search_query:

        rooms = rooms.filter(
            models.Q(room_number__icontains=search_query)
            | models.Q(building__name__icontains=search_query)
            | models.Q(room_type__icontains=search_query)
        )

    # Filter by building

    if selected_building:

        if selected_building.isdecimal():

            rooms = rooms.filter(
                building_id=selected_building
            )

        else:

            rooms = rooms.none()

    # Filter by room type

    if selected_room_type:

        rooms = rooms.filter(
            room_type__iexact=selected_room_type
        )

    # Available buildings

    buildings = HostelBuilding.objects.all().order_by(
        "name"
    )

    # Available room types

    room_types = (
        Room.objects.exclude(room_type="")
        .order_by("room_type")
        .values_list("room_type", flat=True)
        .distinct()
    )

    room_data = []

    for room in rooms:

        occupied = RoomAllocation.objects.filter(
            room=room,
            active=True,
        ).count()

        available_beds = max(
            room.capacity - occupied,
            0
        )

        is_full = available_beds == 0

        # Filter by room availability

        if selected_availability == "available":

            if is_full:
                continue

        elif selected_availability == "full":

            if not is_full:
                continue

        room_data.append({

            "room": room,

            "occupied": occupied,

            "available_beds": available_beds,

            "is_full": is_full,

        })

    context = {

        "room_data": room_data,

        "buildings": buildings,

        "room_types": room_types,

        "search_query": search_query,

        "selected_building": selected_building,

        "selected_room_type": selected_room_type,

        "selected_availability": selected_availability,

        "filtered_count": len(room_data),

    }

    return render(
        request,
        "hostel/room_list.html",
        context
    )


# =========================
# ADD ROOM
# =========================

@role_required("Admin")
def add_room(request):

    buildings = HostelBuilding.objects.all().order_by(
        "name"
    )

    if request.method == "POST":

        building_id = request.POST.get(
            "building", ""
        ).strip()

        room_number = request.POST.get(
            "room_number", ""
        ).strip()

        capacity = request.POST.get(
            "capacity", "2"
        ).strip()

        room_type = request.POST.get(
            "room_type", "Standard"
        ).strip()

        if not all([
            building_id,
            room_number,
            capacity,
            room_type
        ]):

            messages.error(
                request,
                "Please fill in all fields."
            )

        else:

            try:

                building = HostelBuilding.objects.get(
                    id=int(building_id)
                )

                capacity_value = int(capacity)

                if capacity_value < 1:

                    raise ValueError

            except (
                ValueError,
                TypeError,
                HostelBuilding.DoesNotExist,
            ):

                messages.error(
                    request,
                    "Please select a valid building and enter a positive capacity.",
                )

            else:

                if Room.objects.filter(
                    building=building,
                    room_number=room_number,
                ).exists():

                    messages.error(
                        request,
                        "That room number already exists in this building.",
                    )

                else:

                    Room.objects.create(
                        building=building,
                        room_number=room_number,
                        capacity=capacity_value,
                        room_type=room_type,
                    )

                    messages.success(
                        request,
                        "Room added successfully!"
                    )

                    return redirect("room_list")

    return render(
        request,
        "hostel/add_room.html",
        {"buildings": buildings},
    )


# =========================
# ADD HOSTEL BUILDING
# =========================

@role_required("Admin")
def add_building(request):

    if request.method == "POST":

        name = request.POST.get(
            "name", ""
        ).strip()

        location = request.POST.get(
            "location", ""
        ).strip()

        if not name or not location:

            messages.error(
                request,
                "Please fill in all fields."
            )

        else:

            HostelBuilding.objects.create(
                name=name,
                location=location,
            )

            messages.success(
                request,
                "Hostel building added successfully!",
            )

            return redirect("room_list")

    return render(
        request,
        "hostel/add_building.html"
    )


# =========================
# ROOM ALLOCATION LIST
# SEARCH AND FILTER
# =========================

@role_required("Admin", "Staff")
def allocation_list(request):

    search_query = request.GET.get(
        "search", ""
    ).strip()

    selected_status = request.GET.get(
        "status", ""
    ).strip()

    selected_building = request.GET.get(
        "building", ""
    ).strip()

    allocations = RoomAllocation.objects.select_related(
        "student",
        "room",
        "room__building",
    ).order_by("-check_in")

    # Search allocations

    if search_query:

        allocations = allocations.filter(
            models.Q(
                student__full_name__icontains=search_query
            )
            | models.Q(
                student__student_id__icontains=search_query
            )
            | models.Q(
                room__room_number__icontains=search_query
            )
            | models.Q(
                room__building__name__icontains=search_query
            )
        )

    # Filter by allocation status

    if selected_status == "active":

        allocations = allocations.filter(
            active=True
        )

    elif selected_status == "checked_out":

        allocations = allocations.filter(
            active=False
        )

    # Filter by building

    if selected_building:

        if selected_building.isdecimal():

            allocations = allocations.filter(
                room__building_id=selected_building
            )

        else:

            allocations = allocations.none()

    buildings = HostelBuilding.objects.all().order_by(
        "name"
    )

    context = {

        "allocations": allocations,

        "buildings": buildings,

        "search_query": search_query,

        "selected_status": selected_status,

        "selected_building": selected_building,

        "filtered_count": allocations.count(),

    }

    return render(
        request,
        "hostel/allocation_list.html",
        context
    )


# =========================
# ADD ROOM ALLOCATION
# =========================

@role_required("Admin", "Staff")
def add_allocation(request):

    students = Student.objects.all().order_by(
        "full_name"
    )

    rooms = Room.objects.select_related(
        "building"
    ).order_by(
        "building__name",
        "room_number"
    )

    if request.method == "POST":

        student_id = request.POST.get(
            "student", ""
        ).strip()

        room_id = request.POST.get(
            "room", ""
        ).strip()

        check_in_text = request.POST.get(
            "check_in", ""
        ).strip()

        check_out_text = request.POST.get(
            "check_out", ""
        ).strip()

        if not all([
            student_id,
            room_id,
            check_in_text
        ]):

            messages.error(
                request,
                "Please select a student, room, and check-in date.",
            )

        else:

            try:

                student = Student.objects.get(
                    id=int(student_id)
                )

                room = Room.objects.get(
                    id=int(room_id)
                )

                check_in = date.fromisoformat(
                    check_in_text
                )

                check_out = (
                    date.fromisoformat(check_out_text)
                    if check_out_text
                    else None
                )

            except (
                ValueError,
                TypeError,
                Student.DoesNotExist,
                Room.DoesNotExist,
            ):

                messages.error(
                    request,
                    "Please select a valid student, room, and date.",
                )

            else:

                if check_out and check_out <= check_in:

                    messages.error(
                        request,
                        "Check-out date must be after check-in date.",
                    )

                else:

                    try:

                        with transaction.atomic():

                            locked_room = (
                                Room.objects.select_for_update()
                                .get(id=room.id)
                            )

                            already_allocated = (
                                RoomAllocation.objects.filter(
                                    student=student,
                                    active=True,
                                ).exists()
                            )

                            if already_allocated:

                                messages.error(
                                    request,
                                    "This student already has an active allocation.",
                                )

                            else:

                                occupied = (
                                    RoomAllocation.objects.filter(
                                        room=locked_room,
                                        active=True,
                                    ).count()
                                )

                                if occupied >= locked_room.capacity:

                                    messages.error(
                                        request,
                                        "This room is full. Please select another room.",
                                    )

                                else:

                                    RoomAllocation.objects.create(
                                        student=student,
                                        room=locked_room,
                                        check_in=check_in,
                                        check_out=check_out,
                                        active=True,
                                    )

                                    messages.success(
                                        request,
                                        "Room allocated successfully!",
                                    )

                                    return redirect(
                                        "allocation_list"
                                    )

                    except Room.DoesNotExist:

                        messages.error(
                            request,
                            "The selected room no longer exists. Please try again.",
                        )

    return render(
        request,
        "hostel/add_allocation.html",
        {
            "students": students,
            "rooms": rooms,
        },
    )


# =========================
# CHECK OUT STUDENT
# =========================

@role_required("Admin", "Staff")
def checkout_student(request, allocation_id):

    allocation = get_object_or_404(
        RoomAllocation,
        id=allocation_id,
        active=True,
    )

    if request.method == "POST":

        allocation.check_out = timezone.localdate()

        allocation.active = False

        allocation.save()

        messages.success(
            request,
            "Student checked out successfully!",
        )

        return redirect("allocation_list")

    return render(
        request,
        "hostel/checkout_student.html",
        {"allocation": allocation},
    )

# =========================
# STUDENT DETAILS PAGE
# =========================

@role_required("Admin", "Staff", "Student")
def student_detail(request, student_id):

    students = Student.objects.select_related("user")

    # Students can view only their own record

    if is_student_user(request.user):

        students = students.filter(
            user=request.user
        )

    student = get_object_or_404(
        students,
        id=student_id
    )

    # Get all room allocations

    allocations = RoomAllocation.objects.filter(
        student=student
    ).select_related(
        "room",
        "room__building"
    ).order_by("-check_in", "-id")

    # Current active allocation

    active_allocations = allocations.filter(
        active=True
    )

    active_count = active_allocations.count()

    active_allocation = (
        active_allocations.first()
        if active_count == 1
        else None
    )

    # Previous allocation history

    allocation_history = allocations.filter(
        active=False
    )

    context = {

        "student": student,

        "active_allocation": active_allocation,

        "allocation_history": allocation_history,

        "allocation_count": allocations.count(),

        "multiple_allocations": active_count > 1,

        "is_student": is_student_user(request.user),

        "can_edit": request.user.is_superuser,

    }

    return render(
        request,
        "hostel/student_detail.html",
        context
    )

# =========================
# ROOM DETAILS PAGE
# =========================

@role_required("Admin", "Staff")
def room_detail(request, room_id):

    room = get_object_or_404(
        Room.objects.select_related("building"),
        id=room_id
    )

    # All allocation records

    allocations = RoomAllocation.objects.filter(
        room=room
    ).select_related(
        "student"
    ).order_by("-check_in", "-id")

    # Current occupants

    active_allocations = allocations.filter(
        active=True
    )

    occupied = active_allocations.count()

    available_beds = max(
        room.capacity - occupied,
        0
    )

    # Previous occupants

    allocation_history = allocations.filter(
        active=False
    )

    context = {

        "room": room,

        "occupied": occupied,

        "available_beds": available_beds,

        "is_full": available_beds == 0,

        "active_allocations": active_allocations,

        "allocation_history": allocation_history,

        "allocation_count": allocations.count(),

    }

    return render(
        request,
        "hostel/room_detail.html",
        context
    )

# =========================
# ROOM ALLOCATION DETAILS
# =========================

@role_required("Admin", "Staff")
def allocation_detail(request, allocation_id):

    allocation = get_object_or_404(
        RoomAllocation.objects.select_related(
            "student",
            "room",
            "room__building"
        ),
        id=allocation_id
    )

    context = {
        "allocation": allocation,
        "student": allocation.student,
        "room": allocation.room,
        "building": allocation.room.building,
        "can_checkout": allocation.active,
    }

    return render(
        request,
        "hostel/allocation_detail.html",
        context
    )