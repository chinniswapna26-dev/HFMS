from core import react_views
from core import privacy_views
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from core import views
from core import legal_views
from core import activity_views


urlpatterns = [

    path("app/", react_views.react_app, name="react_app"),

    path("app/<path:route>", react_views.react_app),

    path("api/", include("core.api_urls")),

    path("privacy/rights/", privacy_views.privacy_dashboard, name="privacy_dashboard"),

    path("privacy/submit/", privacy_views.submit_privacy_request, name="submit_privacy_request"),

    path("privacy/download/", privacy_views.download_personal_data, name="download_personal_data"),

    path("privacy/manage/", privacy_views.manage_privacy_requests, name="manage_privacy_requests"),

    path("privacy/manage/<int:request_id>/", privacy_views.review_privacy_request, name="review_privacy_request"),


    # Legal and Privacy Pages
    path(
        "privacy/",
        legal_views.privacy_policy,
        name="privacy_policy"
    ),

    path(
        "terms/",
        legal_views.terms_conditions,
        name="terms_conditions"
    ),


    # Notifications
    path(
        "notifications/",
        activity_views.notification_list,
        name="notification_list"
    ),

    path(
        "notifications/<int:notification_id>/read/",
        activity_views.mark_notification_read,
        name="mark_notification_read"
    ),

    path(
        "notifications/read-all/",
        activity_views.mark_all_notifications_read,
        name="mark_all_notifications_read"
    ),

    # Admin Audit Logs
    path(
        "audit-logs/",
        activity_views.audit_log_list,
        name="audit_log_list"
    ),


    # Public Landing Page
    path("welcome/", views.landing_page, name="landing_page"),

    # Django Administration
    path("admin/", admin.site.urls),

    # Dashboard
    path("", views.dashboard, name="dashboard"),

    # Login
    path("login/", views.hfms_login, name="login"),

    # Logout
    path(
        "logout/",
        auth_views.LogoutView.as_view(
            next_page="login"
        ),
        name="logout"
    ),

    # Forgot Password
    path(
        "forgot-password/",
        auth_views.PasswordResetView.as_view(
            template_name="hfms_auth/password_reset.html",
            email_template_name="hfms_auth/password_reset_email.txt",
            html_email_template_name="hfms_auth/password_reset_email.html",
            subject_template_name="hfms_auth/password_reset_subject.txt",
            success_url="/forgot-password/done/"
        ),
        name="password_reset"
    ),

    # Password Reset Request Confirmation
    path(
        "forgot-password/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="hfms_auth/password_reset_done.html"
        ),
        name="password_reset_done"
    ),

    # Set New Password
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="hfms_auth/password_reset_confirm.html",
            success_url="/reset/done/"
        ),
        name="password_reset_confirm"
    ),

    # Password Reset Successful
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="hfms_auth/password_reset_complete.html"
        ),
        name="password_reset_complete"
    ),

    # User Profile
    path("profile/", views.profile, name="profile"),

    # Account Settings
    path("settings/", views.settings_view, name="settings"),

    # Hostel Department
    path("hostel/", include("hostel.urls")),

    # Mess Department
    path("mess/", include("mess.urls")),

    # Security Department
    path("security/", include("security.urls")),

    # Repairs Department
    path("repairs/", include("repairs.urls")),

    # Create Account
    path(
        "create-account/",
        views.create_account,
        name="create_account"
    ),

    # Reset User Credentials
    path(
        "reset-user-credentials/",
        views.reset_user_credentials,
        name="reset_user_credentials"
    ),

    # Manage Staff Departments
    path(
        "manage-staff-departments/",
        views.manage_staff_departments,
        name="manage_staff_departments"
    ),

]


# Custom Error Handlers

handler403 = "core.error_views.custom_permission_denied"

handler404 = "core.error_views.custom_page_not_found"
