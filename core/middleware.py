from django.core.exceptions import PermissionDenied


class DepartmentAccessMiddleware:

    DEPARTMENT_PATHS = {
        "hostel": "Hostel",
        "mess": "Mess",
        "security": "Security",
        "repairs": "Repairs",
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        user = request.user

        if user.is_authenticated and not user.is_superuser:

            profile = getattr(user, "profile", None)

            if profile and profile.role == "Staff":

                path = request.path_info.strip("/")
                section = path.split("/")[0]

                required_department = (
                    self.DEPARTMENT_PATHS.get(section)
                )

                if required_department:

                    if profile.department != required_department:
                        raise PermissionDenied(
                            "You do not have permission "
                            "to access this department."
                        )

        return self.get_response(request)