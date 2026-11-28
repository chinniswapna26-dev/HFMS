from django.db import transaction
from django.utils import timezone

from rest_framework import viewsets, mixins, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError

from hostel.models import (
    Student, HostelBuilding, Room, RoomAllocation
)

from mess.models import (
    MessMenu, MealRecord, MessFeedback
)

from security.models import (
    VisitorLog, SecurityIncident
)

from repairs.models import MaintenanceRequest

from .models import Notification, PrivacyRequest, AuditLog

from .serializers import *

from .api_permissions import (
    get_role,
    get_department,
    DepartmentPermission,
    AdminPermission,
    HFMSUserPermission
)


@api_view(["GET"])
@permission_classes([HFMSUserPermission])
def current_user(request):

    user = request.user

    return Response({
        "id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "role": get_role(user),
        "department": get_department(user),
        "is_superuser": user.is_superuser
    })


@api_view(["GET"])
@permission_classes([HFMSUserPermission])
def dashboard_api(request):

    user = request.user

    role = get_role(user)

    department = get_department(user)

    data = {
        "role": role,
        "department": department,
        "username": user.username,
        "unread_notifications": Notification.objects.filter(
            user=user,
            is_read=False
        ).count()
    }

    if role == "Admin":

        data.update({
            "students": Student.objects.count(),
            "buildings": HostelBuilding.objects.count(),
            "rooms": Room.objects.count(),
            "active_allocations": RoomAllocation.objects.filter(
                active=True
            ).count(),
            "pending_repairs": MaintenanceRequest.objects.filter(
                status="Pending"
            ).count(),
            "visitors": VisitorLog.objects.count(),
            "pending_privacy_requests": PrivacyRequest.objects.filter(
                status="Pending"
            ).count()
        })

    elif role == "Staff":

        if department == "Hostel":

            data.update({
                "students": Student.objects.count(),
                "rooms": Room.objects.count(),
                "active_allocations": RoomAllocation.objects.filter(
                    active=True
                ).count()
            })

        elif department == "Mess":

            data.update({
                "today_menus": MessMenu.objects.filter(
                    date=timezone.localdate()
                ).count(),
                "meal_records": MealRecord.objects.count(),
                "feedback": MessFeedback.objects.count()
            })

        elif department == "Security":

            data.update({
                "visitors": VisitorLog.objects.count(),
                "visitors_inside": VisitorLog.objects.filter(
                    exit_time__isnull=True
                ).count(),
                "incidents": SecurityIncident.objects.count()
            })

        elif department == "Repairs":

            data.update({
                "total_requests": MaintenanceRequest.objects.count(),
                "pending": MaintenanceRequest.objects.filter(
                    status="Pending"
                ).count(),
                "completed": MaintenanceRequest.objects.filter(
                    status="Completed"
                ).count()
            })

    elif role == "Student":

        data.update({
            "active_allocations": RoomAllocation.objects.filter(
                student__user=user,
                active=True
            ).count(),
            "meal_records": MealRecord.objects.filter(
                student__user=user
            ).count(),
            "feedback": MessFeedback.objects.filter(
                student__user=user
            ).count(),
            "maintenance_requests": MaintenanceRequest.objects.filter(
                student__user=user
            ).count(),
            "privacy_requests": PrivacyRequest.objects.filter(
                user=user
            ).count()
        })

    return Response(data)


class DepartmentReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):

    permission_classes = [DepartmentPermission]

    allow_students = False

    department = None


class StudentViewSet(DepartmentReadOnlyViewSet):

    serializer_class = StudentSerializer

    department = "Hostel"

    allow_students = True

    def get_queryset(self):

        records = Student.objects.all().order_by("id")

        if get_role(self.request.user) == "Student":

            records = records.filter(
                user=self.request.user
            )

        return records


class RoomViewSet(DepartmentReadOnlyViewSet):

    serializer_class = RoomSerializer

    department = "Hostel"

    queryset = Room.objects.select_related(
        "building"
    ).order_by("id")


class RoomAllocationViewSet(DepartmentReadOnlyViewSet):

    serializer_class = RoomAllocationSerializer

    department = "Hostel"

    allow_students = True

    def get_queryset(self):

        records = RoomAllocation.objects.select_related(
            "student", "room", "room__building"
        ).order_by("-id")

        if get_role(self.request.user) == "Student":

            records = records.filter(
                student__user=self.request.user
            )

        return records


class MessMenuViewSet(DepartmentReadOnlyViewSet):

    serializer_class = MessMenuSerializer

    department = "Mess"

    allow_students = True

    queryset = MessMenu.objects.all().order_by("-date", "-id")


class MealRecordViewSet(DepartmentReadOnlyViewSet):

    serializer_class = MealRecordSerializer

    department = "Mess"

    allow_students = True

    def get_queryset(self):

        records = MealRecord.objects.select_related(
            "student"
        ).order_by("-date", "-id")

        if get_role(self.request.user) == "Student":

            records = records.filter(
                student__user=self.request.user
            )

        return records


class MessFeedbackViewSet(
    mixins.CreateModelMixin,
    DepartmentReadOnlyViewSet
):

    serializer_class = MessFeedbackSerializer

    department = "Mess"

    allow_students = True

    def get_queryset(self):

        records = MessFeedback.objects.select_related(
            "student"
        ).order_by("-id")

        if get_role(self.request.user) == "Student":

            records = records.filter(
                student__user=self.request.user
            )

        return records

    def perform_create(self, serializer):

        if get_role(self.request.user) != "Student":

            raise PermissionDenied(
                "Only students can submit feedback through this API."
            )

        student = Student.objects.filter(
            user=self.request.user
        ).first()

        if student is None:

            raise ValidationError(
                "No linked student record found."
            )

        serializer.save(student=student)


class VisitorLogViewSet(DepartmentReadOnlyViewSet):

    serializer_class = VisitorLogSerializer

    department = "Security"

    queryset = VisitorLog.objects.all().order_by("-id")


class SecurityIncidentViewSet(DepartmentReadOnlyViewSet):

    serializer_class = SecurityIncidentSerializer

    department = "Security"

    queryset = SecurityIncident.objects.all().order_by("-id")


class MaintenanceRequestViewSet(
    mixins.CreateModelMixin,
    DepartmentReadOnlyViewSet
):

    serializer_class = MaintenanceRequestSerializer

    department = "Repairs"

    allow_students = True

    def get_queryset(self):

        records = MaintenanceRequest.objects.select_related(
            "student", "room", "assigned_staff"
        ).order_by("-id")

        if get_role(self.request.user) == "Student":

            records = records.filter(
                student__user=self.request.user
            )

        return records

    def perform_create(self, serializer):

        if get_role(self.request.user) != "Student":

            raise PermissionDenied(
                "Only students can submit complaints through this API."
            )

        student = Student.objects.filter(
            user=self.request.user
        ).first()

        if student is None:

            raise ValidationError(
                "No linked student record found."
            )

        allocations = list(
            RoomAllocation.objects.filter(
                student=student,
                active=True
            )[:2]
        )

        if len(allocations) != 1:

            raise ValidationError(
                "Exactly one active room allocation is required."
            )

        serializer.save(
            student=student,
            room=allocations[0].room,
            status="Pending",
            assigned_staff=None
        )

    @action(detail=True, methods=["patch"], url_path="update-status")
    def update_status(self, request, pk=None):

        if get_role(request.user) not in ["Admin", "Staff"]:

            raise PermissionDenied(
                "Students cannot update complaint status."
            )

        with transaction.atomic():

            record = self.get_object()

            serializer = MaintenanceStatusSerializer(
                record,
                data=request.data,
                partial=True
            )

            serializer.is_valid(raise_exception=True)

            serializer.save()

        return Response(
            MaintenanceRequestSerializer(record).data
        )


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = NotificationSerializer

    permission_classes = [HFMSUserPermission]

    def get_queryset(self):

        return Notification.objects.filter(
            user=self.request.user
        ).order_by("-created_at", "-id")

    @action(detail=True, methods=["post"], url_path="read")
    def mark_read(self, request, pk=None):

        record = self.get_object()

        record.is_read = True

        record.save(update_fields=["is_read"])

        return Response({
            "message": "Notification marked as read."
        })

    @action(detail=False, methods=["post"], url_path="read-all")
    def mark_all_read(self, request):

        self.get_queryset().filter(
            is_read=False
        ).update(is_read=True)

        return Response({
            "message": "All notifications marked as read."
        })


class PrivacyRequestViewSet(
    mixins.CreateModelMixin,
    viewsets.ReadOnlyModelViewSet
):

    serializer_class = PrivacyRequestSerializer

    permission_classes = [HFMSUserPermission]

    def get_queryset(self):

        records = PrivacyRequest.objects.select_related(
            "user"
        ).order_by("-id")

        if not self.request.user.is_superuser:

            records = records.filter(
                user=self.request.user
            )

        return records

    def perform_create(self, serializer):

        with transaction.atomic():

            record = serializer.save(
                user=self.request.user,
                status="Pending"
            )

            Notification.objects.create(
                user=self.request.user,
                title="Privacy Request Submitted",
                message=f"Privacy request PR-{record.id} submitted.",
                notification_type="Success"
            )

            AuditLog.objects.create(
                user=self.request.user,
                action="CREATE",
                department="Core",
                model_name="PrivacyRequest",
                object_id=str(record.id),
                description=f"Privacy request PR-{record.id} submitted."
            )


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = AuditLogSerializer

    permission_classes = [AdminPermission]

    queryset = AuditLog.objects.select_related(
        "user"
    ).order_by("-created_at", "-id")
