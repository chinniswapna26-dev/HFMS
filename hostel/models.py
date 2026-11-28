from django.db import models
from django.conf import settings


class Student(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_record"
    )

    student_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    course = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"


class HostelBuilding(models.Model):

    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Room(models.Model):

    building = models.ForeignKey(
        HostelBuilding,
        on_delete=models.CASCADE,
        related_name="rooms"
    )

    room_number = models.CharField(max_length=20)
    capacity = models.PositiveIntegerField(default=2)
    room_type = models.CharField(
        max_length=50,
        default="Standard"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["building", "room_number"],
                name="unique_room_per_building"
            )
        ]

    def __str__(self):
        return f"{self.building} - Room {self.room_number}"


class RoomAllocation(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name="allocations"
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="allocations"
    )

    check_in = models.DateField()
    check_out = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.student} - {self.room}"