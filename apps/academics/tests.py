import io
from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Assessment, AttendanceRecord, Subject


class AcademicsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="student", password="StrongPass!2026")
        self.other = User.objects.create_user(username="other", password="StrongPass!2026")
        self.subject = Subject.objects.create(
            user=self.user, code="4350702", name="Machine Learning", semester=5, credits=4, target_score=75
        )
        self.client.force_login(self.user)

    def test_subject_code_normalized_and_scoped(self):
        self.client.post(reverse("academics:subjects"), {
            "code": "4350703",
            "name": "DBMS",
            "semester": 5,
            "credits": 4,
            "target_score": 70,
        })
        self.assertTrue(Subject.objects.filter(user=self.user, code="4350703").exists())

        # Another user cannot delete this user's subject
        self.client.force_login(self.other)
        response = self.client.post(reverse("academics:subject_delete", args=[self.subject.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Subject.objects.filter(pk=self.subject.pk).exists())

    def test_assessment_clean_rejects_score_above_max(self):
        bad = Assessment(
            subject=self.subject,
            title="Impossible",
            assessment_type=Assessment.Type.QUIZ,
            score_obtained=25,
            max_score=20,
            date=date(2026, 12, 1),
        )
        with self.assertRaises(ValidationError):
            bad.clean()

    def test_attendance_update_same_date(self):
        self.client.post(reverse("academics:attendance"), {
            "subject": self.subject.id,
            "date": "2026-12-01",
            "status": AttendanceRecord.Status.ABSENT,
        })
        self.client.post(reverse("academics:attendance"), {
            "subject": self.subject.id,
            "date": "2026-12-01",
            "status": AttendanceRecord.Status.PRESENT,
        })
        self.assertEqual(AttendanceRecord.objects.filter(subject=self.subject).count(), 1)
        self.assertEqual(
            AttendanceRecord.objects.get(subject=self.subject).status,
            AttendanceRecord.Status.PRESENT,
        )

    def test_csv_import_and_export(self):
        csv_content = (
            "subject_code,subject_name,semester,title,assessment_type,score_obtained,max_score,date,notes\n"
            "4350702,Machine Learning,5,Unit 1 Quiz,quiz,16,20,2026-12-05,Good\n"
            "4350702,Machine Learning,5,Bad Row,quiz,25,20,2026-12-06,Invalid\n"
        )
        upload = SimpleUploadedFile("marks.csv", csv_content.encode("utf-8"), content_type="text/csv")
        resp = self.client.post(reverse("academics:assessment_import"), {"csv_file": upload})
        self.assertRedirects(resp, reverse("academics:assessments"))
        self.assertEqual(Assessment.objects.filter(subject=self.subject).count(), 1)

        export_resp = self.client.get(reverse("academics:assessment_export"))
        self.assertEqual(export_resp.status_code, 200)
        self.assertIn("Unit 1 Quiz", export_resp.content.decode("utf-8"))
