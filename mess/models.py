
from django.db import models
from hostel.models import Student


class MessMenu(models.Model):
    MEAL_CHOICES = [
        ("Breakfast", "Breakfast"),
        ("Lunch", "Lunch"),
        ("Dinner", "Dinner"),
    ]

    date = models.DateField()
    meal_type = models.CharField(max_length=20, choices=MEAL_CHOICES)
    menu_items = models.TextField()

    def __str__(self):
        return f"{self.date} - {self.meal_type}"


class MealRecord(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="meal_records"
    )
    date = models.DateField()
    meal_type = models.CharField(max_length=20)
    attended = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student} - {self.date}"


class MessFeedback(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="mess_feedback"
    )
    rating = models.PositiveSmallIntegerField()
    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.student}"
