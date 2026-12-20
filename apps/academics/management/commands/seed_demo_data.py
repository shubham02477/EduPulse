from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.academics.models import Assessment, AttendanceRecord, Subject

User = get_user_model()


class Command(BaseCommand):
    help = "Seed sample Diploma Computer Engineering Semester 5 data for a user."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username",
            default="demo_student",
            help="Username to attach demo data to (created if missing).",
        )
        parser.add_argument(
            "--password",
            default="EduPulse@123",
            help="Password used only if the demo user needs to be created.",
        )

    def handle(self, *args, **options):
        username = options["username"]
        password = options["password"]
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "first_name": "Demo",
                "last_name": "Student",
                "email": f"{username}@example.com",
            },
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS(f"Created user '{username}' (password: {password})"))

        subject_defs = [
            ("4350701", "Python & Django", 5, 4, 80),
            ("4350702", "Machine Learning", 5, 4, 72),
            ("4350703", "Database Management (SQL)", 5, 4, 75),
            ("4350704", "Java Programming", 5, 4, 70),
            ("4350705", "Computer Networks", 5, 3, 68),
        ]
        subjects = {}
        for code, name, sem, credits, target in subject_defs:
            subj, _ = Subject.objects.get_or_create(
                user=user,
                code=code,
                defaults={"name": name, "semester": sem, "credits": credits, "target_score": target},
            )
            subjects[code] = subj

        today = timezone.localdate()
        assessment_defs = [
            ("4350701", "Django Models Quiz", Assessment.Type.QUIZ, 18, 20, 42),
            ("4350701", "REST Views Lab", Assessment.Type.LAB, 23, 25, 28),
            ("4350701", "Mid-Sem Exam", Assessment.Type.MID_SEM, 26, 30, 14),
            ("4350702", "Linear Regression Assignment", Assessment.Type.ASSIGNMENT, 13, 20, 40),
            ("4350702", "NumPy & Pandas Quiz", Assessment.Type.QUIZ, 12, 20, 26),
            ("4350702", "Mid-Sem Exam", Assessment.Type.MID_SEM, 17, 30, 12),
            ("4350703", "ER Diagram Assignment", Assessment.Type.ASSIGNMENT, 18, 20, 38),
            ("4350703", "SQL Joins Lab", Assessment.Type.LAB, 21, 25, 22),
            ("4350703", "Mid-Sem Exam", Assessment.Type.MID_SEM, 24, 30, 10),
            ("4350704", "OOP Concepts Quiz", Assessment.Type.QUIZ, 14, 20, 36),
            ("4350704", "Collections Lab", Assessment.Type.LAB, 19, 25, 20),
            ("4350704", "Mid-Sem Exam", Assessment.Type.MID_SEM, 20, 30, 8),
            ("4350705", "OSI Layers Quiz", Assessment.Type.QUIZ, 11, 20, 34),
            ("4350705", "Subnetting Assignment", Assessment.Type.ASSIGNMENT, 12, 20, 18),
            ("4350705", "Mid-Sem Exam", Assessment.Type.MID_SEM, 16, 30, 6),
        ]
        added_a = 0
        for code, title, a_type, got, mx, days_ago in assessment_defs:
            _, was_created = Assessment.objects.get_or_create(
                subject=subjects[code],
                title=title,
                defaults={
                    "assessment_type": a_type,
                    "score_obtained": got,
                    "max_score": mx,
                    "date": today - timedelta(days=days_ago),
                },
            )
            added_a += int(was_created)

        attendance_rates = {
            "4350701": 0.92,
            "4350702": 0.72,
            "4350703": 0.88,
            "4350704": 0.80,
            "4350705": 0.64,
        }
        added_att = 0
        for code, rate in attendance_rates.items():
            for i in range(25):
                day = today - timedelta(days=i * 2)
                is_present = ((i + 1) / 25) <= rate or (i % 7 == 0 and rate >= 0.7)
                if code == "4350705" and i % 3 == 0:
                    status = AttendanceRecord.Status.ABSENT
                elif code == "4350702" and i % 4 == 0:
                    status = AttendanceRecord.Status.ABSENT
                else:
                    status = AttendanceRecord.Status.PRESENT if is_present else AttendanceRecord.Status.ABSENT
                _, was_created = AttendanceRecord.objects.get_or_create(
                    subject=subjects[code],
                    date=day,
                    defaults={"status": status},
                )
                added_att += int(was_created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(subjects)} subjects, {added_a} assessments, and {added_att} attendance records for '{username}'."
            )
        )
