from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.academics.models import Assessment, AttendanceRecord, PredictionLog, Subject

from .ml import predict_outcome
from .services import build_dashboard_analytics


class AnalyticsAndMlTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="mluser", password="StrongPass!2026")
        s1 = Subject.objects.create(user=self.user, code="S1", name="Python", target_score=75)
        s2 = Subject.objects.create(user=self.user, code="S2", name="Networks", target_score=70)
        Assessment.objects.create(
            subject=s1, title="Quiz 1", assessment_type=Assessment.Type.QUIZ,
            score_obtained=18, max_score=20, date=date(2026, 12, 1),
        )
        Assessment.objects.create(
            subject=s2, title="Quiz 1", assessment_type=Assessment.Type.QUIZ,
            score_obtained=10, max_score=20, date=date(2026, 12, 2),
        )
        AttendanceRecord.objects.create(subject=s1, date=date(2026, 12, 1), status=AttendanceRecord.Status.PRESENT)
        AttendanceRecord.objects.create(subject=s2, date=date(2026, 12, 1), status=AttendanceRecord.Status.ABSENT)

    def test_pandas_analytics_identifies_weak_subject_and_correlation(self):
        data = build_dashboard_analytics(self.user)
        self.assertTrue(data["has_data"])
        self.assertEqual(data["kpis"]["avg_score"], 70.0)
        self.assertEqual(data["kpis"]["attendance_pct"], 50.0)
        self.assertEqual(data["kpis"]["weak_count"], 1)
        self.assertEqual(data["weak_subjects"][0]["code"], "S2")
        self.assertIsNotNone(data["kpis"]["correlation"])

    def test_ml_predictor_returns_bounded_outputs(self):
        res = predict_outcome(
            attendance_pct=90,
            midsem_pct=82,
            assignment_pct=88,
            study_hours_per_day=4.0,
            previous_cpi=8.2,
        )
        self.assertGreaterEqual(res["predicted_score"], 0)
        self.assertLessEqual(res["predicted_score"], 100)
        self.assertGreaterEqual(res["pass_probability"], 0)
        self.assertLessEqual(res["pass_probability"], 100)
        self.assertIn("mae", res["metrics"])
        self.assertIn("r2", res["metrics"])

    def test_predict_view_logs_history_for_authenticated_user(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("analytics:predict"), {
            "attendance_pct": 60,
            "midsem_pct": 48,
            "assignment_pct": 55,
            "study_hours_per_day": 1.5,
            "previous_cpi": 5.8,
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(PredictionLog.objects.filter(user=self.user).exists())

    def test_dashboard_and_landing_render(self):
        self.assertEqual(self.client.get(reverse("analytics:landing")).status_code, 200)
        self.client.force_login(self.user)
        resp = self.client.get(reverse("analytics:dashboard"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Networks")
