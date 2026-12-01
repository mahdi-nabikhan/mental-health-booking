from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from reviews.models import Review
from reviews.permissions import HasBookedSlot, IsPatient, IsReviewOwner, IsTherapist
from .serializers import (
    PatientReviewCreateSerializer,
    PatientReviewListSerializer,
    PatientReviewUpdateSerializer,
    PublicReviewSerializer,
    TherapistReviewSerializer,
)


class ApprovedReviewListView(generics.ListAPIView):
    """لیست عمومی نظرات تأییدشده برای صفحه دیدگاه‌ها"""

    permission_classes = [AllowAny]
    serializer_class = PublicReviewSerializer

    def get_queryset(self):
        return Review.objects.filter(status=Review.Status.APPROVED).select_related(
            "patient"
        )


class PatientReviewCreateView(generics.CreateAPIView):
    """ثبت نظر جدید توسط بیمار دارای نوبت رزرو‌شده"""

    permission_classes = [IsPatient, HasBookedSlot]
    serializer_class = PatientReviewCreateSerializer

    def perform_create(self, serializer):
        serializer.save(
            patient=self.request.user.patient_profile,
            status=Review.Status.PENDING,
        )


class PatientMyReviewsView(generics.ListAPIView):
    """مشاهده نظرات ثبت‌شده توسط بیمار لاگین‌شده"""

    permission_classes = [IsPatient]
    serializer_class = PatientReviewListSerializer

    def get_queryset(self):
        return Review.objects.filter(patient=self.request.user.patient_profile)


class PatientReviewUpdateView(generics.UpdateAPIView):
    """ویرایش نظر توسط خود بیمار"""

    permission_classes = [IsPatient, IsReviewOwner]
    serializer_class = PatientReviewUpdateSerializer
    http_method_names = ["patch", "put"]

    def get_queryset(self):
        return Review.objects.filter(patient=self.request.user.patient_profile)


class TherapistReviewListView(generics.ListAPIView):
    """مشاهده همه نظرات برای تراپیست"""

    permission_classes = [IsTherapist]
    serializer_class = TherapistReviewSerializer

    def get_queryset(self):
        queryset = Review.objects.select_related("patient", "patient__user")
        status_param = self.request.query_params.get("status")
        valid_statuses = {choice.value for choice in Review.Status}
        if status_param in valid_statuses:
            queryset = queryset.filter(status=status_param)
        return queryset


class TherapistReviewStatusUpdateView(generics.UpdateAPIView):
    """تأیید یا رد کردن نظر توسط تراپیست"""

    permission_classes = [IsTherapist]
    serializer_class = TherapistReviewSerializer
    queryset = Review.objects.select_related("patient", "patient__user")
    http_method_names = ["patch"]

    def patch(self, request, *args, **kwargs):
        review = self.get_object()
        new_status = request.data.get("status")
        allowed_statuses = {
            Review.Status.APPROVED,
            Review.Status.REJECTED,
            Review.Status.PENDING,
        }
        if new_status not in allowed_statuses:
            return Response(
                {
                    "detail": "وضعیت نامعتبر است. مقادیر مجاز: pending, approved, rejected"
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        review.status = new_status
        review.save(update_fields=["status", "updated_at"])
        serializer = self.get_serializer(review)
        return Response(serializer.data, status=status.HTTP_200_OK)