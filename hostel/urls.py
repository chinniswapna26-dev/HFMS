from django.urls import path
from . import views

urlpatterns = [

    # Hostel Dashboard
    path("", views.hostel_dashboard, name="hostel_dashboard"),

    # Student Management
    path("add-student/", views.add_student, name="add_student"),

    path("students/<int:student_id>/",
         views.student_detail, name="student_detail"),

    path("edit-student/<int:student_id>/",
         views.edit_student, name="edit_student"),

    path("delete-student/<int:student_id>/",
         views.delete_student, name="delete_student"),

    # Room Management
    path("rooms/", views.room_list, name="room_list"),

    path("rooms/add/", views.add_room, name="add_room"),

    path("rooms/<int:room_id>/",
         views.room_detail, name="room_detail"),

    # Building Management
    path("buildings/add/", views.add_building, name="add_building"),

    # Room Allocation Management
    path("allocations/",
         views.allocation_list, name="allocation_list"),

    path("allocations/add/",
         views.add_allocation, name="add_allocation"),

    # Room Allocation Details
    path("allocations/<int:allocation_id>/",
         views.allocation_detail, name="allocation_detail"),

    # Student Checkout
    path("allocations/checkout/<int:allocation_id>/",
         views.checkout_student, name="checkout_student"),

]