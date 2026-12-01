from rest_framework import serializers
from booking.models import Appointment
from reviews.models import Review


class PublicReviewSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            "id",
            "author_name",
            "rating",
            "comment",
            "is_anonymous",
            "created_at",
        ]

    def get_author_name(self, obj):
        if obj.is_anonymous:
            return "مراجع ناشناس"
        full_name = f"{obj.patient.first_name} {obj.patient.last_name}".strip()
        return full_name or "مراجع"


class PatientReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["id", "rating", "comment", "is_anonymous", "status", "created_at"]
        read_only_fields = ["id", "status", "created_at"]

    def validate(self, attrs):
        request = self.context.get("request")
        patient = getattr(request.user, "patient_profile", None) if request else None

        has_slot = (
            patient is not None
            and Appointment.objects.filter(patient=patient)
            .exclude(status=Appointment.Status.CANCELLED)
            .exists()
        )
        if not has_slot:
            raise serializers.ValidationError(
                "شما هنوز هیچ نوبت/اسلات فعالی رزرو نکرده‌اید و امکان ثبت نظر ندارید."
            )
        return attrs

    def validate_comment(self, value):
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise serializers.ValidationError("متن نظر باید حداقل ۵ کاراکتر باشد.")
        return cleaned


class PatientReviewListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = [
            "id",
            "rating",
            "comment",
            "is_anonymous",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class PatientReviewUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["id", "rating", "comment", "is_anonymous", "status", "updated_at"]
        read_only_fields = ["id", "status", "updated_at"]

    def validate_comment(self, value):
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise serializers.ValidationError("متن نظر باید حداقل ۵ کاراکتر باشد.")
        return cleaned


class TherapistReviewSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    patient_email = serializers.EmailField(source="patient.user.email", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "patient_name",
            "patient_email",
            "rating",
            "comment",
            "is_anonymous",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "patient_name",
            "patient_email",
            "rating",
            "comment",
            "is_anonymous",
            "created_at",
            "updated_at",
        ]

    def get_patient_name(self, obj):
        full_name = f"{obj.patient.first_name} {obj.patient.last_name}".strip()
        return full_name or obj.patient.user.email