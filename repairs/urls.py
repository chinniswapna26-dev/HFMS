from django.urls import path
from . import views

urlpatterns = [
    path("", views.repairs_dashboard, name="repairs_dashboard"),

    path("requests/", views.request_list, name="request_list"),

    path("requests/add/", views.add_request, name="add_request"),

    path("requests/<int:request_id>/", views.request_detail, name="request_detail"),

    path("requests/<int:request_id>/edit/", views.edit_request, name="edit_request"),

    path("requests/<int:request_id>/delete/", views.delete_request, name="delete_request"),
]