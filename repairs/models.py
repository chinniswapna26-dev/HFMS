from django.db import models
from hostel.models import Student, Room


class MaintenanceStaff(models.Model):
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.name


class MaintenanceRequest(models.Model):

    CATEGORY_CHOICES = [
        ("Electrical", "Electrical"),
        ("Plumbing", "Plumbing"),
        ("Furniture", "Furniture"),
        ("Cleaning", "Cleaning"),
        ("Other", "Other"),
    ]

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("In Progress", "In Progress"),
        ("Completed", "Completed"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="maintenance_requests"
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT
    )

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField()

    assigned_staff = models.ForeignKey(
        MaintenanceStaff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.category} - {self.student}"