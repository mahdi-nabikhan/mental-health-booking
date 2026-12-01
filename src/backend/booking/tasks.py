import logging
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from booking.models import Appointment, AppointmentSlot
from booking.sms import send_pattern_sms

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_booking_sms_task(self, appointment_id: int) -> None:
    appointment = (
        Appointment.objects.select_related(
            "patient__user",
            "slot__therapist__user",
        )
        .filter(id=appointment_id)
        .first()
    )
    if not appointment or appointment.status == Appointment.Status.CANCELLED:
        return

    slot = appointment.slot
    date_str = slot.date.strftime("%Y-%m-%d")
    time_str = slot.time.strftime("%H:%M")

    patient_phone = getattr(appointment.patient, "phone_number", None) or getattr(
        appointment.patient.user, "phone_number", None
    )
    therapist_phone = getattr(slot.therapist, "phone_number", None) or getattr(
        slot.therapist.user, "phone_number", None
    )

    if patient_phone:
        send_pattern_sms(
            phone_number=patient_phone,
            template=settings.SMS_PATIENT_TEMPLATE,
            date_str=date_str,
            time_str=time_str,
        )

    if therapist_phone:
        send_pattern_sms(
            phone_number=therapist_phone,
            template=settings.SMS_THERAPIST_TEMPLATE,
            date_str=date_str,
            time_str=time_str,
        )


@shared_task
def cleanup_expired_free_slots_task() -> int:
    today = timezone.localdate()
    deleted_count, _ = AppointmentSlot.objects.filter(
        date__lt=today,
        appointments__isnull=True,
    ).delete()
    logger.info("Deleted %s expired free slots before %s", deleted_count, today)
    return deleted_count