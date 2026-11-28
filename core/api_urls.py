from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import api_views
from . import react_auth_views
from . import public_api

router = DefaultRouter()

router.register(
    "students",
    api_views.StudentViewSet,
    basename="api-students"
)

router.register(
    "rooms",
    api_views.RoomViewSet,
    basename="api-rooms"
)

router.register(
    "allocations",
    api_views.RoomAllocationViewSet,
    basename="api-allocations"
)

router.register(
    "menus",
    api_views.MessMenuViewSet,
    basename="api-menus"
)

router.register(
    "meals",
    api_views.MealRecordViewSet,
    basename="api-meals"
)

router.register(
    "feedback",
    api_views.MessFeedbackViewSet,
    basename="api-feedback"
)

router.register(
    "visitors",
    api_views.VisitorLogViewSet,
    basename="api-visitors"
)

router.register(
    "incidents",
    api_views.SecurityIncidentViewSet,
    basename="api-incidents"
)

router.register(
    "repairs",
    api_views.MaintenanceRequestViewSet,
    basename="api-repairs"
)

router.register(
    "notifications",
    api_views.NotificationViewSet,
    basename="api-notifications"
)

router.register(
    "privacy-requests",
    api_views.PrivacyRequestViewSet,
    basename="api-privacy"
)

router.register(
    "audit-logs",
    api_views.AuditLogViewSet,
    basename="api-audit"
)

urlpatterns = [

    path(
        "public-statistics/",
        public_api.public_statistics,
        name="api-public-statistics"
    ),

    path(
        "auth/csrf/",
        react_auth_views.csrf_token,
        name="api-csrf"
    ),

    path(
        "auth/login/",
        react_auth_views.react_login,
        name="api-login"
    ),

    path(
        "auth/logout/",
        react_auth_views.react_logout,
        name="api-logout"
    ),

    path(
        "me/",
        api_views.current_user,
        name="api-me"
    ),

    path(
        "dashboard/",
        api_views.dashboard_api,
        name="api-dashboard"
    ),

    path("", include(router.urls)),

]