from django.urls import path
from . import views

urlpatterns = [

    # Mess Dashboard
    path("", views.mess_dashboard, name="mess_dashboard"),

    # Mess Menu
    path("menus/", views.menu_list, name="menu_list"),
    path("menus/add/", views.add_menu, name="add_menu"),
    path("menus/<int:menu_id>/", views.menu_detail, name="menu_detail"),
    path("menus/<int:menu_id>/edit/", views.edit_menu, name="edit_menu"),
    path("menus/<int:menu_id>/delete/", views.delete_menu, name="delete_menu"),

    # Meal Attendance
    path("meals/", views.meal_records, name="meal_records"),
    path("meals/add/", views.add_meal_record, name="add_meal_record"),
    path("meals/<int:record_id>/", views.meal_record_detail, name="meal_record_detail"),
    path("meals/<int:record_id>/edit/", views.edit_meal_record, name="edit_meal_record"),
    path("meals/<int:record_id>/delete/", views.delete_meal_record, name="delete_meal_record"),

    # Mess Feedback
    path("feedback/", views.feedback_list, name="feedback_list"),
    path("feedback/add/", views.add_feedback, name="add_feedback"),
    path("feedback/<int:feedback_id>/", views.feedback_detail, name="feedback_detail"),
    path("feedback/<int:feedback_id>/edit/", views.edit_feedback, name="edit_feedback"),
    path("feedback/<int:feedback_id>/delete/", views.delete_feedback, name="delete_feedback"),

]