from rest_framework.permissions import BasePermission


VALID_DEPARTMENTS = (
    "Hostel",
    "Mess",
    "Security",
    "Repairs"
)


def get_role(user):

    if not user.is_authenticated:
        return "Guest"

    if not user.is_active:
        return "Unassigned"

    if user.is_superuser:
        return "Admin"

    profile = getattr(user, "profile", None)

    role = getattr(profile, "role", None)

    if role in ("Staff", "Student"):
        return role

    return "Unassigned"


def get_department(user):

    profile = getattr(user, "profile", None)

    department = getattr(profile, "department", None)

    if department in VALID_DEPARTMENTS:
        return department

    return None


class DepartmentPermission(BasePermission):

    message = "You do not have permission to access this resource."

    def has_permission(self, request, view):

        role = get_role(request.user)

        if role == "Admin":
            return True

        if role == "Staff":

            user_department = get_department(request.user)

            view_department = getattr(
                view,
                "department",
                None
            )

            return (
                user_department in VALID_DEPARTMENTS
                and user_department == view_department
            )

        if role == "Student":

            return getattr(
                view,
                "allow_students",
                False
            )

        return False


class AdminPermission(BasePermission):

    def has_permission(self, request, view):

        return get_role(request.user) == "Admin"


class HFMSUserPermission(BasePermission):

    def has_permission(self, request, view):

        return get_role(request.user) in (
            "Admin",
            "Staff",
            "Student"
        )