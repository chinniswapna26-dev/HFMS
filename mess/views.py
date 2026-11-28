from datetime import date as calendar_date

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone

from .models import MessMenu, MealRecord, MessFeedback
from hostel.models import Student
from core.decorators import role_required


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
# MESS DASHBOARD
# =========================

@role_required("Admin", "Student", "Staff")
def mess_dashboard(request):

    today = timezone.localdate()
    is_student = is_student_user(request.user)

    today_menus = MessMenu.objects.filter(date=today)

    breakfast_menus = today_menus.filter(
        meal_type__iexact="Breakfast"
    )

    lunch_menus = today_menus.filter(
        meal_type__iexact="Lunch"
    )

    dinner_menus = today_menus.filter(
        meal_type__iexact="Dinner"
    )

    context = {
        "is_student": is_student,
        "today": today,
        "breakfast_menus": breakfast_menus,
        "lunch_menus": lunch_menus,
        "dinner_menus": dinner_menus,
    }

    if is_student:

        student = Student.objects.filter(
            user=request.user
        ).first()

        my_feedback = MessFeedback.objects.filter(
            student__user=request.user
        ).order_by("-created_at")

        context.update({
            "student": student,
            "feedback_count": my_feedback.count(),
            "recent_feedback": my_feedback[:5],
        })

    else:

        context.update({
            "menu_count": MessMenu.objects.count(),
            "meal_count": MealRecord.objects.count(),
            "feedback_count": MessFeedback.objects.count(),
        })

    return render(
        request,
        "mess/dashboard.html",
        context
    )


# =========================
# MENU LIST
# SEARCH AND FILTER
# =========================

@role_required("Admin", "Student", "Staff")
def menu_list(request):

    search_query = request.GET.get(
        "search", ""
    ).strip()

    selected_meal_type = request.GET.get(
        "meal_type", ""
    ).strip()

    selected_date = request.GET.get(
        "date", ""
    ).strip()

    menus = MessMenu.objects.all().order_by("-date")

    if search_query:

        menus = menus.filter(
            Q(menu_items__icontains=search_query)
            | Q(meal_type__icontains=search_query)
        )

    if selected_meal_type:

        menus = menus.filter(
            meal_type__iexact=selected_meal_type
        )

    if selected_date:

        try:

            menus = menus.filter(
                date=calendar_date.fromisoformat(
                    selected_date
                )
            )

        except ValueError:

            menus = menus.none()

    meal_types = (
        MessMenu.objects.exclude(meal_type="")
        .order_by("meal_type")
        .values_list("meal_type", flat=True)
        .distinct()
    )

    context = {
        "menus": menus,
        "meal_types": meal_types,
        "search_query": search_query,
        "selected_meal_type": selected_meal_type,
        "selected_date": selected_date,
        "filtered_count": menus.count(),
    }

    return render(
        request,
        "mess/menu_list.html",
        context
    )


# =========================
# ADD MENU
# =========================

@role_required("Admin")
def add_menu(request):

    if request.method == "POST":

        date = request.POST.get("date")
        meal_type = request.POST.get("meal_type")

        menu_items = request.POST.get(
            "menu_items", ""
        ).strip()

        if date and meal_type and menu_items:

            MessMenu.objects.create(
                date=date,
                meal_type=meal_type,
                menu_items=menu_items,
            )

            messages.success(
                request,
                "Menu added successfully."
            )

            return redirect("menu_list")

        messages.error(
            request,
            "Please fill in all fields."
        )

    return render(
        request,
        "mess/add_menu.html"
    )


# =========================
# MEAL RECORDS
# SEARCH AND FILTER
# =========================

@role_required("Admin", "Staff")
def meal_records(request):

    search_query = request.GET.get(
        "search", ""
    ).strip()

    selected_meal_type = request.GET.get(
        "meal_type", ""
    ).strip()

    selected_date = request.GET.get(
        "date", ""
    ).strip()

    selected_attendance = request.GET.get(
        "attendance", ""
    ).strip()

    records = MealRecord.objects.select_related(
        "student"
    ).order_by("-date")

    if search_query:

        records = records.filter(
            Q(student__full_name__icontains=search_query)
            | Q(student__student_id__icontains=search_query)
            | Q(meal_type__icontains=search_query)
        )

    if selected_meal_type:

        records = records.filter(
            meal_type__iexact=selected_meal_type
        )

    if selected_date:

        try:

            records = records.filter(
                date=calendar_date.fromisoformat(
                    selected_date
                )
            )

        except ValueError:

            records = records.none()

    if selected_attendance == "present":

        records = records.filter(attended=True)

    elif selected_attendance == "absent":

        records = records.filter(attended=False)

    meal_types = (
        MealRecord.objects.exclude(meal_type="")
        .order_by("meal_type")
        .values_list("meal_type", flat=True)
        .distinct()
    )

    context = {
        "records": records,
        "meal_types": meal_types,
        "search_query": search_query,
        "selected_meal_type": selected_meal_type,
        "selected_date": selected_date,
        "selected_attendance": selected_attendance,
        "filtered_count": records.count(),
    }

    return render(
        request,
        "mess/meal_records.html",
        context
    )


# =========================
# ADD MEAL RECORD
# =========================

@role_required("Admin", "Staff")
def add_meal_record(request):

    students = Student.objects.all().order_by(
        "full_name"
    )

    if request.method == "POST":

        student_id = request.POST.get("student")
        date = request.POST.get("date")
        meal_type = request.POST.get("meal_type")

        attended = request.POST.get("attended") == "yes"

        if student_id and date and meal_type:

            student = get_object_or_404(
                Student,
                id=student_id
            )

            MealRecord.objects.create(
                student=student,
                date=date,
                meal_type=meal_type,
                attended=attended,
            )

            messages.success(
                request,
                "Meal record added successfully!"
            )

            return redirect("meal_records")

        messages.error(
            request,
            "Please fill in all required fields."
        )

    return render(
        request,
        "mess/add_meal_record.html",
        {"students": students}
    )


# =========================
# FEEDBACK LIST
# SEARCH AND FILTER
# =========================

@role_required("Admin", "Staff", "Student")
def feedback_list(request):

    is_student = is_student_user(request.user)

    search_query = request.GET.get(
        "search", ""
    ).strip()

    selected_rating = request.GET.get(
        "rating", ""
    ).strip()

    feedback = MessFeedback.objects.select_related(
        "student"
    ).order_by("-created_at")

    student = None

    # Students can view only their own feedback

    if is_student:

        student = Student.objects.filter(
            user=request.user
        ).first()

        feedback = feedback.filter(
            student__user=request.user
        )

    # Search feedback

    if search_query:

        if is_student:

            feedback = feedback.filter(
                comments__icontains=search_query
            )

        else:

            feedback = feedback.filter(
                Q(student__full_name__icontains=search_query)
                | Q(student__student_id__icontains=search_query)
                | Q(comments__icontains=search_query)
            )

    # Filter by rating

    if selected_rating in ["1", "2", "3", "4", "5"]:

        feedback = feedback.filter(
            rating=int(selected_rating)
        )

    context = {
        "is_student": is_student,
        "student": student,
        "feedback": feedback,
        "search_query": search_query,
        "selected_rating": selected_rating,
        "ratings": ["1", "2", "3", "4", "5"],
        "filtered_count": feedback.count(),
    }

    return render(
        request,
        "mess/feedback_list.html",
        context
    )


# =========================
# ADD FEEDBACK
# ADMIN AND STUDENT
# =========================

@role_required("Admin", "Student")
def add_feedback(request):

    is_student = is_student_user(request.user)

    student = None

    if is_student:

        student = Student.objects.filter(
            user=request.user
        ).first()

        if student is None:

            messages.error(
                request,
                "Your account is not linked to a student record. "
                "Please contact the administrator."
            )

            return redirect("mess_dashboard")

        students = Student.objects.filter(
            user=request.user
        )

    else:

        students = Student.objects.all().order_by(
            "full_name"
        )

    if request.method == "POST":

        rating = request.POST.get(
            "rating", ""
        ).strip()

        comments = request.POST.get(
            "comments", ""
        ).strip()

        student_id = request.POST.get(
            "student", ""
        ).strip()

        if rating not in ["1", "2", "3", "4", "5"]:

            messages.error(
                request,
                "Please select a valid rating from 1 to 5."
            )

        elif not comments:

            messages.error(
                request,
                "Please enter your feedback comments."
            )

        elif not is_student and not student_id.isdecimal():

            messages.error(
                request,
                "Please select a valid student."
            )

        else:

            # Student identity comes from the logged-in account.
            # Ignore submitted student ID for Student users.

            if not is_student:

                student = get_object_or_404(
                    Student,
                    id=student_id
                )

            MessFeedback.objects.create(
                student=student,
                rating=int(rating),
                comments=comments,
            )

            messages.success(
                request,
                "Feedback submitted successfully!"
            )

            return redirect("feedback_list")

    context = {
        "is_student": is_student,
        "student": student,
        "students": students,
        "ratings": ["1", "2", "3", "4", "5"],
    }

    return render(
        request,
        "mess/add_feedback.html",
        context
    )


# =========================
# EDIT MENU
# =========================

@role_required("Admin")
def edit_menu(request, menu_id):

    menu = get_object_or_404(
        MessMenu,
        id=menu_id
    )

    if request.method == "POST":

        menu.date = request.POST.get("date")
        menu.meal_type = request.POST.get("meal_type")

        menu.menu_items = request.POST.get(
            "menu_items", ""
        ).strip()

        if menu.date and menu.meal_type and menu.menu_items:

            menu.save()

            messages.success(
                request,
                "Menu updated successfully!"
            )

            return redirect("menu_list")

        messages.error(
            request,
            "Please fill in all fields."
        )

    return render(
        request,
        "mess/edit_menu.html",
        {"menu": menu}
    )


# =========================
# DELETE MENU
# =========================

@role_required("Admin")
def delete_menu(request, menu_id):

    menu = get_object_or_404(
        MessMenu,
        id=menu_id
    )

    if request.method == "POST":

        menu.delete()

        messages.success(
            request,
            "Menu deleted successfully!"
        )

    return redirect("menu_list")


# =========================
# EDIT MEAL RECORD
# =========================

@role_required("Admin", "Staff")
def edit_meal_record(request, record_id):

    record = get_object_or_404(
        MealRecord,
        id=record_id
    )

    students = Student.objects.all().order_by(
        "full_name"
    )

    if request.method == "POST":

        student_id = request.POST.get("student")
        date = request.POST.get("date")
        meal_type = request.POST.get("meal_type")

        if not student_id or not date or not meal_type:

            messages.error(
                request,
                "Please fill in all required fields."
            )

        else:

            record.student = get_object_or_404(
                Student,
                id=student_id
            )

            record.date = date
            record.meal_type = meal_type

            record.attended = (
                request.POST.get("attended") == "True"
            )

            record.save()

            messages.success(
                request,
                "Meal record updated successfully!"
            )

            return redirect("meal_records")

    return render(
        request,
        "mess/edit_meal_record.html",
        {
            "record": record,
            "students": students
        },
    )


# =========================
# DELETE MEAL RECORD
# =========================

@role_required("Admin", "Staff")
def delete_meal_record(request, record_id):

    record = get_object_or_404(
        MealRecord,
        id=record_id
    )

    if request.method == "POST":

        record.delete()

        messages.success(
            request,
            "Meal record deleted successfully!"
        )

    return redirect("meal_records")


# =========================
# EDIT FEEDBACK
# ADMIN ONLY
# =========================

@role_required("Admin")
def edit_feedback(request, feedback_id):

    feedback = get_object_or_404(
        MessFeedback,
        id=feedback_id
    )

    students = Student.objects.all().order_by(
        "full_name"
    )

    if request.method == "POST":

        student_id = request.POST.get(
            "student", ""
        ).strip()

        rating = request.POST.get(
            "rating", ""
        ).strip()

        comments = request.POST.get(
            "comments", ""
        ).strip()

        if (
            not student_id.isdecimal()
            or rating not in ["1", "2", "3", "4", "5"]
        ):

            messages.error(
                request,
                "Please select a student and a rating from 1 to 5."
            )

        else:

            feedback.student = get_object_or_404(
                Student,
                id=student_id
            )

            feedback.rating = int(rating)
            feedback.comments = comments

            feedback.save()

            messages.success(
                request,
                "Feedback updated successfully!"
            )

            return redirect("feedback_list")

    return render(
        request,
        "mess/edit_feedback.html",
        {
            "feedback": feedback,
            "students": students
        },
    )


# =========================
# DELETE FEEDBACK
# ADMIN ONLY
# =========================

@role_required("Admin")
def delete_feedback(request, feedback_id):

    feedback = get_object_or_404(
        MessFeedback,
        id=feedback_id
    )

    if request.method == "POST":

        feedback.delete()

        messages.success(
            request,
            "Feedback deleted successfully!"
        )

    return redirect("feedback_list")


# =========================
# MESS MENU DETAILS
# =========================

@role_required("Admin", "Staff", "Student")
def menu_detail(request, menu_id):

    menu = get_object_or_404(
        MessMenu,
        id=menu_id
    )

    context = {
        "menu": menu,
        "is_student": is_student_user(request.user),
        "can_edit": request.user.is_superuser,
        "is_today": menu.date == timezone.localdate(),
    }

    return render(
        request,
        "mess/menu_detail.html",
        context
    )


# =========================
# MEAL ATTENDANCE DETAILS
# =========================

@role_required("Admin", "Staff")
def meal_record_detail(request, record_id):

    record = get_object_or_404(
        MealRecord.objects.select_related("student"),
        id=record_id
    )

    context = {
        "record": record,
        "student": record.student,
        "can_edit": True,
        "can_delete": True,
    }

    return render(
        request,
        "mess/meal_record_detail.html",
        context
    )


# =========================
# MESS FEEDBACK DETAILS
# =========================

@role_required("Admin", "Staff", "Student")
def feedback_detail(request, feedback_id):

    feedback_records = MessFeedback.objects.select_related(
        "student"
    )

    if is_student_user(request.user):

        feedback_records = feedback_records.filter(
            student__user=request.user
        )

    feedback = get_object_or_404(
        feedback_records,
        id=feedback_id
    )

    context = {
        "feedback": feedback,
        "student": feedback.student,
        "is_student": is_student_user(request.user),
        "can_edit": request.user.is_superuser,
        "can_delete": request.user.is_superuser,
        "stars": range(1, 6),
    }

    return render(
        request,
        "mess/feedback_detail.html",
        context
    )