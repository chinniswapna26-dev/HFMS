from rest_framework import serializers

from hostel.models import Student, Room, RoomAllocation
from mess.models import MessMenu, MealRecord, MessFeedback
from security.models import VisitorLog, SecurityIncident
from repairs.models import MaintenanceRequest

from .models import Notification, PrivacyRequest, AuditLog


class StudentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Student
        fields = [
            "id", "student_id", "full_name",
            "email", "phone", "course"
        ]


class RoomSerializer(serializers.ModelSerializer):

    building_name = serializers.CharField(
        source="building.name",
        read_only=True
    )

    occupied = serializers.SerializerMethodField()

    available_beds = serializers.SerializerMethodField()

    def get_occupied(self, obj):

        return obj.allocations.filter(
            active=True
        ).count()

    def get_available_beds(self, obj):

        return max(
            obj.capacity - self.get_occupied(obj),
            0
        )

    class Meta:
        model = Room
        fields = [
            "id", "building", "building_name",
            "room_number", "capacity", "room_type",
            "occupied", "available_beds"
        ]


class RoomAllocationSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True
    )

    room_number = serializers.CharField(
        source="room.room_number",
        read_only=True
    )

    building_name = serializers.CharField(
        source="room.building.name",
        read_only=True
    )

    class Meta:
        model = RoomAllocation
        fields = [
            "id", "student", "student_name",
            "room", "room_number", "building_name",
            "check_in", "check_out", "active"
        ]


class MessMenuSerializer(serializers.ModelSerializer):

    class Meta:
        model = MessMenu
        fields = [
            "id", "date", "meal_type", "menu_items"
        ]


class MealRecordSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True
    )

    class Meta:
        model = MealRecord
        fields = [
            "id", "student", "student_name",
            "date", "meal_type", "attended"
        ]


class MessFeedbackSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True
    )

    rating = serializers.IntegerField(
        min_value=1,
        max_value=5
    )

    comments = serializers.CharField(
        max_length=5000,
        allow_blank=False
    )

    class Meta:
        model = MessFeedback
        fields = [
            "id", "student", "student_name",
            "rating", "comments", "created_at"
        ]

        read_only_fields = [
            "student", "created_at"
        ]


class VisitorLogSerializer(serializers.ModelSerializer):

    class Meta:
        model = VisitorLog
        fields = [
            "id", "visitor_name", "visitor_phone",
            "student_host", "purpose",
            "entry_time", "exit_time"
        ]


class SecurityIncidentSerializer(serializers.ModelSerializer):

    class Meta:
        model = SecurityIncident
        fields = [
            "id", "incident_type", "description",
            "reported_at", "status"
        ]


class MaintenanceRequestSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True
    )

    room_number = serializers.CharField(
        source="room.room_number",
        read_only=True
    )

    staff_name = serializers.CharField(
        source="assigned_staff.name",
        read_only=True,
        default=None
    )

    description = serializers.CharField(
        max_length=5000,
        allow_blank=False
    )

    class Meta:
        model = MaintenanceRequest

        fields = [
            "id", "student", "student_name",
            "room", "room_number", "category",
            "description", "assigned_staff",
            "staff_name", "status", "created_at"
        ]

        read_only_fields = [
            "student", "room", "assigned_staff",
            "status", "created_at"
        ]


class MaintenanceStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = MaintenanceRequest

        fields = [
            "status", "assigned_staff"
        ]


class NotificationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Notification

        fields = [
            "id", "title", "message",
            "notification_type",
            "is_read", "created_at"
        ]

        read_only_fields = fields


class PrivacyRequestSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
        default=None
    )

    description = serializers.CharField(
        max_length=5000,
        allow_blank=False
    )

    class Meta:
        model = PrivacyRequest

        fields = [
            "id", "username", "request_type",
            "subject", "description", "status",
            "admin_response", "created_at",
            "updated_at"
        ]

        read_only_fields = [
            "username", "status", "admin_response",
            "created_at", "updated_at"
        ]


class AuditLogSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
        default=None
    )

    class Meta:
        model = AuditLog

        fields = [
            "id", "username", "action",
            "department", "model_name",
            "object_id", "description",
            "created_at"
        ]

        read_only_fields = fields
