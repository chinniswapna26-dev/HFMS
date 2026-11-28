from django.db.models.signals import (
    pre_save,
    post_save,
    post_delete,
)

from django.contrib.auth.signals import (
    user_logged_in,
    user_logged_out,
)

from django.dispatch import receiver
from django.db import transaction

from core.models import AuditLog, Notification
from core.activity import get_current_user


DEPARTMENTS = {
    "hostel": "Hostel",
    "mess": "Mess",
    "security": "Security",
    "repairs": "Repairs",
}


def create_audit(
    action,
    department,
    model_name,
    object_id,
    description,
    user=None,
):

    AuditLog.objects.create(
        user=user,
        action=action,
        department=department,
        model_name=model_name,
        object_id=str(object_id),
        description=description,
    )


def notify_student(instance, title, message, kind="Info"):

    student = getattr(instance, "student", None)

    if student and student.user_id:

        Notification.objects.create(
            user_id=student.user_id,
            title=title,
            message=message,
            notification_type=kind,
        )


# ==========================================
# CAPTURE PREVIOUS RECORD STATE
# ==========================================

@receiver(pre_save)
def capture_previous_state(sender, instance, **kwargs):

    if kwargs.get("raw"):
        return

    if sender._meta.app_label not in DEPARTMENTS:
        return

    instance._previous_state = None

    if instance.pk:

        instance._previous_state = (
            sender.objects.filter(
                pk=instance.pk
            ).values().first()
        )


# ==========================================
# CREATE AND UPDATE AUDIT LOGS
# ==========================================

@receiver(post_save)
def track_record_save(sender, instance, created, **kwargs):

    if kwargs.get("raw"):
        return

    app_label = sender._meta.app_label

    if app_label not in DEPARTMENTS:
        return

    department = DEPARTMENTS[app_label]
    model_name = sender.__name__

    action = "CREATE" if created else "UPDATE"

    previous = getattr(
        instance,
        "_previous_state",
        None
    ) or {}

    description = (
        f"{model_name} record #{instance.pk} "
        f"{'created' if created else 'updated'}."
    )

    # Room allocation notifications

    if model_name == "RoomAllocation":

        if created:

            notify_student(
                instance,
                "Room Allocated",
                "A hostel room has been allocated to you. "
                "Check My Hostel for details.",
                "Success",
            )

        elif previous.get("active") is True and not instance.active:

            action = "CHECKOUT"

            description = (
                f"Room allocation #{instance.pk} checked out."
            )

            notify_student(
                instance,
                "Hostel Checkout",
                "Your hostel room checkout has been recorded.",
                "Info",
            )

    # Maintenance notifications

    if model_name == "MaintenanceRequest":

        if created:

            notify_student(
                instance,
                "Complaint Submitted",
                f"Your maintenance request #{instance.pk} "
                "has been submitted successfully.",
                "Success",
            )

        elif (
            "status" in previous
            and previous["status"] != instance.status
        ):

            action = "STATUS_CHANGE"

            description = (
                f"Maintenance request #{instance.pk} "
                f"status changed from "
                f"{previous['status']} to {instance.status}."
            )

            notify_student(
                instance,
                "Maintenance Status Updated",
                f"Your maintenance request #{instance.pk} "
                f"is now {instance.status}.",
                "Success" if instance.status == "Completed"
                else "Info",
            )

    create_audit(
        action=action,
        department=department,
        model_name=model_name,
        object_id=instance.pk,
        description=description,
        user=get_current_user(),
    )


# ==========================================
# DELETE AUDIT LOGS
# ==========================================

@receiver(post_delete)
def track_record_delete(sender, instance, **kwargs):

    app_label = sender._meta.app_label

    if app_label not in DEPARTMENTS:
        return

    create_audit(
        action="DELETE",
        department=DEPARTMENTS[app_label],
        model_name=sender.__name__,
        object_id=instance.pk,
        description=(
            f"{sender.__name__} record "
            f"#{instance.pk} deleted."
        ),
        user=get_current_user(),
    )


# ==========================================
# LOGIN ACTIVITY
# ==========================================

@receiver(user_logged_in)
def track_login(sender, request, user, **kwargs):

    create_audit(
        action="LOGIN",
        department="Core",
        model_name="User",
        object_id=user.pk,
        description="User logged into HFMS.",
        user=user,
    )


# ==========================================
# LOGOUT ACTIVITY
# ==========================================

@receiver(user_logged_out)
def track_logout(sender, request, user, **kwargs):

    if user and user.is_authenticated:

        create_audit(
            action="LOGOUT",
            department="Core",
            model_name="User",
            object_id=user.pk,
            description="User logged out of HFMS.",
            user=user,
        )
