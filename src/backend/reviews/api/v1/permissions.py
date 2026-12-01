from rest_framework.permissions import BasePermission
from booking.models import Appointment


class IsPatient(BasePermission):
    message = "فقط کاربران دارای پروفایل بیمار به این بخش دسترسی دارند."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "patient_profile")
        )


class HasBookedSlot(BasePermission):
    message = "برای ثبت نظر، ابتدا باید حداقل یک نوبت/اسلات رزرو کرده باشید."

    def has_permission(self, request, view):
        if not (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "patient_profile")
        ):
            return False

        return (
            Appointment.objects.filter(patient=request.user.patient_profile)
            .exclude(status=Appointment.Status.CANCELLED)
            .exists()
        )


class IsReviewOwner(BasePermission):
    message = "شما فقط می‌توانید نظرهای ثبت‌شده توسط خودتان را ویرایش کنید."

    def has_object_permission(self, request, view, obj):
        if not (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "patient_profile")
        ):
            return False
        return obj.patient_id == request.user.patient_profile.id


class IsTherapist(BasePermission):
    message = "فقط کاربران دارای پروفایل تراپیست به این بخش دسترسی دارند."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (
                hasattr(request.user, "therapist_profile")
                or request.user.is_staff
            )
        )