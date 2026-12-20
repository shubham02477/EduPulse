from django.contrib import admin

from .models import Assessment, AttendanceRecord, PredictionLog, Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "user", "semester", "credits", "target_score")
    list_filter = ("semester", "credits")
    search_fields = ("code", "name", "user__username")


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "assessment_type", "score_obtained", "max_score", "date")
    list_filter = ("assessment_type", "date")
    search_fields = ("title", "subject__code", "subject__name")


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("subject", "date", "status")
    list_filter = ("status", "date")
    search_fields = ("subject__code", "subject__name")


@admin.register(PredictionLog)
class PredictionLogAdmin(admin.ModelAdmin):
    list_display = ("user", "subject", "predicted_score", "pass_probability", "risk_level", "created_at")
    list_filter = ("risk_level", "created_at")
