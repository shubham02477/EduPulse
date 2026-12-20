from django.urls import path

from .views import (
    assessment_delete,
    assessment_export,
    assessment_import,
    assessment_list,
    attendance_delete,
    attendance_list,
    subject_delete,
    subject_list,
)

app_name = "academics"

urlpatterns = [
    path("subjects/", subject_list, name="subjects"),
    path("subjects/<int:pk>/delete/", subject_delete, name="subject_delete"),
    path("assessments/", assessment_list, name="assessments"),
    path("assessments/<int:pk>/delete/", assessment_delete, name="assessment_delete"),
    path("assessments/export/", assessment_export, name="assessment_export"),
    path("assessments/import/", assessment_import, name="assessment_import"),
    path("attendance/", attendance_list, name="attendance"),
    path("attendance/<int:pk>/delete/", attendance_delete, name="attendance_delete"),
]
