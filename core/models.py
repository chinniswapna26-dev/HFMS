from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ("Admin", "Admin"),
        ("Student", "Student"),
        ("Staff", "Staff"),
    ]

    DEPARTMENT_CHOICES = [
        ("Hostel", "Hostel"),
        ("Mess", "Mess"),
        ("Security", "Security"),
        ("Repairs", "Maintenance and Repairs"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="Student",
    )

    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES,
        blank=True,
        null=True,
        default=None,
    )

    def __str__(self):
        if self.role == "Staff" and self.department:
            return (
                f"{self.user.username} - "
                f"{self.role} - {self.department}"
            )

        return f"{self.user.username} - {self.role}"


# ==========================================
# NOTIFICATION MODEL
# ==========================================

class Notification(models.Model):

    TYPE_CHOICES = [
        ("Info", "Information"),
        ("Success", "Success"),
        ("Warning", "Warning"),
        ("Alert", "Alert"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    title = models.CharField(max_length=150)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default="Info",
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["user", "is_read", "created_at"]
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.title}"


# ==========================================
# AUDIT LOG MODEL
# ==========================================

class AuditLog(models.Model):

    ACTION_CHOICES = [
        ("CREATE", "Create"),
        ("UPDATE", "Update"),
        ("DELETE", "Delete"),
        ("LOGIN", "Login"),
        ("LOGOUT", "Logout"),
        ("CHECKOUT", "Check Out"),
        ("STATUS_CHANGE", "Status Change"),
        ("ACCESS_DENIED", "Access Denied"),
    ]

    DEPARTMENT_CHOICES = [
        ("Core", "Core System"),
        ("Hostel", "Hostel"),
        ("Mess", "Mess"),
        ("Security", "Security"),
        ("Repairs", "Maintenance and Repairs"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )

    action = models.CharField(
        max_length=30,
        choices=ACTION_CHOICES,
    )

    department = models.CharField(
        max_length=30,
        choices=DEPARTMENT_CHOICES,
        default="Core",
    )

    model_name = models.CharField(
        max_length=100,
        blank=True,
        default="",
    )

    object_id = models.CharField(
        max_length=100,
        blank=True,
        default="",
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(fields=["created_at"]),
            models.Index(fields=["department", "action"]),
        ]

    def __str__(self):

        username = (
            self.user.username
            if self.user
            else "System or Deleted User"
        )

        return f"{username} - {self.action} - {self.department}"


# ==========================================
# PERSONAL DATA RIGHTS AND GRIEVANCE MODEL
# ==========================================

class PrivacyRequest(models.Model):

    REQUEST_TYPES = [
        ("ACCESS", "Data Access"),
        ("CORRECTION", "Data Correction"),
        ("ERASURE", "Data Erasure"),
        ("GRIEVANCE", "Privacy Grievance"),
    ]

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("In Progress", "In Progress"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
        ("Completed", "Completed"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="privacy_requests",
    )

    request_type = models.CharField(
        max_length=20,
        choices=REQUEST_TYPES,
    )

    subject = models.CharField(
        max_length=150,
    )

    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending",
    )

    admin_response = models.TextField(
        blank=True,
        default="",
    )

    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_privacy_requests",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:

        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["user", "status"]
            ),
            models.Index(
                fields=["request_type", "status"]
            ),
        ]

    def __str__(self):

        return (
            f"PR-{self.pk} - "
            f"{self.get_request_type_display()} - "
            f"{self.status}"
        )

