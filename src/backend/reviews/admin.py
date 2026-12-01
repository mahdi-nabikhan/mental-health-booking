from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "rating", "status", "is_anonymous", "created_at")
    list_filter = ("status", "is_anonymous", "created_at")
    search_fields = ("patient__first_name", "patient__last_name", "comment")
    list_editable = ("status",)