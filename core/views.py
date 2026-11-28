from django.shortcuts import render, redirect
from django.contrib.auth import (
    authenticate,
    login,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction

from .models import UserProfile

from hostel.models import (
    Student,
    HostelBuilding,
    Room,
    RoomAllocation,
)

from repairs.models import MaintenanceRequest
from security.models import VisitorLog


# ==========================================
# PUBLIC LANDING PAGE
# ==========================================

def landing_page(request):

    context = {
        "building_count": HostelBuilding.objects.count(),
        "room_count": Room.objects.count(),
        "department_count": 4,
        "service_count": 4,
    }

    return render(request, "core/landing.html", context)


# ==========================================
# LOGIN WITH AUTOMATIC ROLE DETECTION
# ==========================================

def hfms_login(request):

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is None:

            messages.error(
                request,
                "Incorrect username or password."
            )

            return render(request, "core/login.html")

        if not user.is_superuser:

            try:

                role = user.profile.role

                if role not in {"Student", "Staff"}:

                    messages.error(
                        request,
                        "Invalid account role."
                    )

                    return render(request, "core/login.html")

            except UserProfile.DoesNotExist:

                messages.error(
                    request,
                    "Your account has no role profile. Contact Admin."
                )

                return render(request, "core/login.html")

        login(request, user)

        return redirect("dashboard")

    return render(request, "core/login.html")


# ==========================================
# DASHBOARD WITH DATABASE COUNTS
# ==========================================

@login_required
def dashboard(request):

    if request.user.is_superuser:

        role = "Admin"

    else:

        try:

            role = request.user.profile.role

        except UserProfile.DoesNotExist:

            role = "Unassigned"

    context = {
        "user_role": role,
    }

    if request.user.is_superuser:

        context.update({

            "student_count":
                Student.objects.count(),

            "building_count":
                HostelBuilding.objects.count(),

            "room_count":
                Room.objects.count(),

            "active_allocations":
                RoomAllocation.objects.filter(
                    active=True
                ).count(),

            "pending_repairs":
                MaintenanceRequest.objects.filter(
                    status="Pending"
                ).count(),

            "visitor_count":
                VisitorLog.objects.count(),

        })

    return render(request, "core/dashboard.html", context)


# ==========================================
# PROFILE
# ==========================================

@login_required
def profile(request):

    user = request.user

    if user.is_superuser:

        role = "Admin"

    else:

        try:

            role = user.profile.role

        except UserProfile.DoesNotExist:

            role = "Unassigned"

    context = {
        "profile_user": user,
        "user_role": role,
    }

    return render(request, "core/profile.html", context)


# ==========================================
# SETTINGS - EDIT PROFILE AND CHANGE PASSWORD
# ==========================================

@login_required
def settings_view(request):

    user = request.user

    if request.method == "POST":

        action = request.POST.get("action", "")

        # UPDATE PROFILE

        if action == "update_profile":

            first_name = request.POST.get(
                "first_name", ""
            ).strip()

            last_name = request.POST.get(
                "last_name", ""
            ).strip()

            email = request.POST.get(
                "email", ""
            ).strip()

            # Validate name length

            if len(first_name) > 150 or len(last_name) > 150:

                messages.error(
                    request,
                    "First name and last name must not exceed 150 characters."
                )

                return redirect(request.path)

            # Validate email

            if email:

                try:

                    validate_email(email)

                except ValidationError:

                    messages.error(
                        request,
                        "Please enter a valid email address."
                    )

                    return redirect(request.path)

            if len(email) > 254:

                messages.error(
                    request,
                    "Email address is too long."
                )

                return redirect(request.path)

            # Check duplicate email

            if email and User.objects.filter(
                email__iexact=email
            ).exclude(pk=user.pk).exists():

                messages.error(
                    request,
                    "This email address is already used by another account."
                )

                return redirect(request.path)

            # Save updated profile information

            user.first_name = first_name
            user.last_name = last_name
            user.email = email

            user.save(
                update_fields=[
                    "first_name",
                    "last_name",
                    "email",
                ]
            )

            messages.success(
                request,
                "Your profile has been updated successfully!"
            )

            return redirect(request.path)

        # CHANGE PASSWORD

        elif action == "change_password":

            current_password = request.POST.get(
                "current_password", ""
            )

            new_password = request.POST.get(
                "new_password", ""
            )

            confirm_password = request.POST.get(
                "confirm_password", ""
            )

            # Check required fields

            if not current_password or not new_password or not confirm_password:

                messages.error(
                    request,
                    "Please fill in all password fields."
                )

                return redirect(request.path)

            # Verify current password

            if not user.check_password(current_password):

                messages.error(
                    request,
                    "Your current password is incorrect."
                )

                return redirect(request.path)

            # Check matching passwords

            if new_password != confirm_password:

                messages.error(
                    request,
                    "New password and confirm password do not match."
                )

                return redirect(request.path)

            # Prevent reuse of current password

            if current_password == new_password:

                messages.error(
                    request,
                    "Your new password must be different from your current password."
                )

                return redirect(request.path)

            # Validate new password

            try:

                validate_password(
                    new_password,
                    user=user
                )

            except ValidationError as errors:

                for error in errors.messages:

                    messages.error(request, error)

                return redirect(request.path)

            # Save new password securely

            user.set_password(new_password)

            user.save(update_fields=["password"])

            # Keep the user logged in

            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Your password has been changed successfully!"
            )

            return redirect(request.path)

        else:

            messages.error(
                request,
                "Invalid account settings action."
            )

            return redirect(request.path)

    return render(request, "core/settings.html")


# ==========================================
# CREATE USER ACCOUNT WITH DEPARTMENT
# ==========================================

@login_required
def create_account(request):

    # Only Admin can create accounts

    if not request.user.is_superuser:

        messages.error(
            request,
            "You do not have permission to create accounts."
        )

        return redirect("dashboard")

    if request.method == "POST":

        username = request.POST.get(
            "username", ""
        ).strip()

        email = request.POST.get(
            "email", ""
        ).strip()

        password = request.POST.get(
            "password", ""
        )

        confirm_password = request.POST.get(
            "confirm_password", ""
        )

        role = request.POST.get(
            "role", ""
        ).strip()

        department = request.POST.get(
            "department", ""
        ).strip()

        valid_roles = {
            "Admin",
            "Student",
            "Staff"
        }

        valid_departments = {
            "Hostel",
            "Mess",
            "Security",
            "Repairs"
        }

        # Validate required fields

        if not username or not password:

            messages.error(
                request,
                "Username and password are required."
            )

        # Validate username length

        elif len(username) > 150:

            messages.error(
                request,
                "Username must not exceed 150 characters."
            )

        # Check duplicate username

        elif User.objects.filter(
            username=username
        ).exists():

            messages.error(
                request,
                "That username already exists."
            )

        # Check matching passwords

        elif password != confirm_password:

            messages.error(
                request,
                "The passwords do not match."
            )

        # Validate role

        elif role not in valid_roles:

            messages.error(
                request,
                "Please select a valid role."
            )

        # Department is mandatory for Staff

        elif role == "Staff" and department not in valid_departments:

            messages.error(
                request,
                "Please select a valid department for the Staff account."
            )

        # Validate email length

        elif len(email) > 254:

            messages.error(
                request,
                "Email address is too long."
            )

        # Check duplicate email

        elif email and User.objects.filter(
            email__iexact=email
        ).exists():

            messages.error(
                request,
                "This email address is already used by another account."
            )

        else:

            # Validate username format and email

            try:

                User._meta.get_field(
                    "username"
                ).run_validators(username)

                if email:

                    validate_email(email)

            except ValidationError as errors:

                for error in errors.messages:

                    messages.error(request, error)

                return render(
                    request,
                    "core/create_account.html"
                )

            # Validate password strength

            try:

                validate_password(
                    password,
                    user=User(
                        username=username,
                        email=email
                    )
                )

            except ValidationError as errors:

                for error in errors.messages:

                    messages.error(request, error)

                return render(
                    request,
                    "core/create_account.html"
                )

            # Admin and Student do not need departments

            if role != "Staff":

                department = None

            # Create user and profile together

            with transaction.atomic():

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                )

                # Administrator permissions

                if role == "Admin":

                    user.is_staff = True
                    user.is_superuser = True

                    user.save(
                        update_fields=[
                            "is_staff",
                            "is_superuser"
                        ]
                    )

                # Save role and department

                profile, created = UserProfile.objects.update_or_create(
                    user=user,
                    defaults={
                        "role": role,
                        "department": department,
                    },
                )

            # Display success message

            if role == "Staff":

                messages.success(
                    request,
                    f"Staff account '{username}' was created successfully. "
                    f"Assigned Department: {profile.get_department_display()}."
                )

            else:

                messages.success(
                    request,
                    f"{role} account '{username}' was created successfully."
                )

            return redirect("create_account")

    return render(request, "core/create_account.html")


# ==========================================
# RESET USERNAME AND PASSWORD
# ==========================================

@login_required
def reset_user_credentials(request):

    if not request.user.is_superuser:

        messages.error(
            request,
            "Only Admin can reset usernames and passwords."
        )

        return redirect("dashboard")

    if request.method == "POST":

        old_username = request.POST.get(
            "old_username", ""
        ).strip()

        new_username = request.POST.get(
            "new_username", ""
        ).strip()

        new_password = request.POST.get(
            "new_password", ""
        )

        confirm_password = request.POST.get(
            "confirm_password", ""
        )

        try:

            user = User.objects.get(
                username=old_username
            )

            if not new_username and not new_password:

                messages.error(
                    request,
                    "Enter a new username or password."
                )

            elif (
                new_username
                and User.objects.filter(
                    username=new_username
                ).exclude(pk=user.pk).exists()
            ):

                messages.error(
                    request,
                    "This username is already taken."
                )

            elif new_password and new_password != confirm_password:

                messages.error(
                    request,
                    "Passwords do not match."
                )

            else:

                if new_username:

                    user.username = new_username

                if new_password:

                    try:

                        validate_password(
                            new_password,
                            user=user
                        )

                    except ValidationError as errors:

                        for error in errors.messages:

                            messages.error(request, error)

                        return render(
                            request,
                            "core/reset_user_credentials.html"
                        )

                with transaction.atomic():

                    if new_password:

                        user.set_password(new_password)

                    user.save()

                if user.pk == request.user.pk and new_password:

                    update_session_auth_hash(
                        request,
                        user
                    )

                messages.success(
                    request,
                    "User credentials updated successfully!"
                )

                return redirect("reset_user_credentials")

        except User.DoesNotExist:

            messages.error(
                request,
                "User not found. Please check the existing username."
            )

    return render(
        request,
        "core/reset_user_credentials.html"
    )

# ==========================================
# MANAGE STAFF DEPARTMENTS
# ==========================================

@login_required
def manage_staff_departments(request):

    if not request.user.is_superuser:

        messages.error(
            request,
            "Only Admin can manage Staff departments."
        )

        return redirect("dashboard")

    departments = UserProfile.DEPARTMENT_CHOICES

    valid_departments = {
        value for value, label in departments
    }

    staff_profiles = UserProfile.objects.filter(
        role="Staff",
        user__is_superuser=False
    ).select_related("user").order_by("user__username")

    if request.method == "POST":

        staff_id = request.POST.get(
            "staff_id", ""
        ).strip()

        department = request.POST.get(
            "department", ""
        ).strip()

        if not staff_id.isdecimal():

            messages.error(
                request,
                "Please select a valid Staff account."
            )

        elif department not in valid_departments:

            messages.error(
                request,
                "Please select a valid department."
            )

        else:

            staff_profile = staff_profiles.filter(
                pk=staff_id
            ).first()

            if staff_profile is None:

                messages.error(
                    request,
                    "Staff account not found."
                )

            else:

                staff_profile.department = department

                staff_profile.save(
                    update_fields=["department"]
                )

                messages.success(
                    request,
                    f"Department updated successfully for "
                    f"{staff_profile.user.username}. "
                    f"Assigned Department: "
                    f"{staff_profile.get_department_display()}."
                )

        return redirect("manage_staff_departments")

    context = {
        "staff_profiles": staff_profiles,
        "departments": departments,
        "staff_count": staff_profiles.count(),
        "assigned_count": staff_profiles.filter(
            department__in=valid_departments
        ).count(),
        "unassigned_count": staff_profiles.exclude(
            department__in=valid_departments
        ).count(),
    }

    return render(
        request,
        "core/manage_staff_departments.html",
        context
    )