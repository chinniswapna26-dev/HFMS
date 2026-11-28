from django.db import models


class VisitorLog(models.Model):
    visitor_name = models.CharField(max_length=100)
    visitor_phone = models.CharField(max_length=15)

    student_host = models.ForeignKey(
        "hostel.Student",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    purpose = models.CharField(max_length=200)
    entry_time = models.DateTimeField(auto_now_add=True)
    exit_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.visitor_name


class SecurityIncident(models.Model):

    INCIDENT_CHOICES = [
        ("Safety", "Safety"),
        ("Property", "Property"),
        ("Access", "Unauthorized Access"),
        ("Other", "Other"),
    ]

    incident_type = models.CharField(
        max_length=20,
        choices=INCIDENT_CHOICES
    )

    description = models.TextField()
    reported_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, default="Reported")

    def __str__(self):
        return f"{self.incident_type} - {self.reported_at}"