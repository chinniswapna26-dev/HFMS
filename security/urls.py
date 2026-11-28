from django.urls import path
from . import views

urlpatterns = [
    # Security Dashboard
    path("", views.security_dashboard, name="security_dashboard"),

    # Visitor Records
    path("visitors/", views.visitor_list, name="visitor_list"),
    path("visitors/add/", views.add_visitor, name="add_visitor"),
    path(
        "visitors/<int:visitor_id>/edit/",
        views.edit_visitor,
        name="edit_visitor",
    ),
    path(
        "visitors/<int:visitor_id>/delete/",
        views.delete_visitor,
        name="delete_visitor",
    ),

    path(
        "visitors/<int:visitor_id>/",
        views.visitor_detail,
        name="visitor_detail",
    ),

    # Security Incidents
    path("incidents/", views.incident_list, name="incident_list"),

    path(
        "incidents/<int:incident_id>/",
        views.incident_detail,
        name="incident_detail",
    ),
]