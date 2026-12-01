from django.urls import path
from .views import (
    ApprovedReviewListView,
    PatientMyReviewsView,
    PatientReviewCreateView,
    PatientReviewUpdateView,
    TherapistReviewListView,
    TherapistReviewStatusUpdateView,
)

app_name = "reviews_v1"

urlpatterns = [
    path("", ApprovedReviewListView.as_view(), name="approved-list"),
    path("create/", PatientReviewCreateView.as_view(), name="patient-create"),
    path("my/", PatientMyReviewsView.as_view(), name="patient-my-list"),
    path("<int:pk>/update/", PatientReviewUpdateView.as_view(), name="patient-update"),
    path("therapist/", TherapistReviewListView.as_view(), name="therapist-list"),
    path(
        "therapist/<int:pk>/status/",
        TherapistReviewStatusUpdateView.as_view(),
        name="therapist-status-update",
    ),
]