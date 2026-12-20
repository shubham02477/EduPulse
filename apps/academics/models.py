from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Subject(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subjects",
    )
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=120)
    semester = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(8)],
    )
    credits = models.PositiveSmallIntegerField(
        default=4,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    target_score = models.FloatField(
        default=70.0,
        validators=[MinValueValidator(35.0), MaxValueValidator(100.0)],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["semester", "code"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "code"],
                name="unique_subject_code_per_user",
            )
        ]

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} — {self.name}"


class Assessment(models.Model):
    class Type(models.TextChoices):
        QUIZ = "quiz", "Quiz"
        ASSIGNMENT = "assignment", "Assignment"
        LAB = "lab", "Lab Practical"
        MID_SEM = "mid_sem", "Mid-Sem Exam"
        FINAL = "final", "Final Exam"

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="assessments",
    )
    title = models.CharField(max_length=140)
    assessment_type = models.CharField(
        max_length=20,
        choices=Type.choices,
        default=Type.QUIZ,
    )
    score_obtained = models.FloatField(validators=[MinValueValidator(0.0)])
    max_score = models.FloatField(validators=[MinValueValidator(0.01)])
    date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]

    @property
    def percentage(self) -> float:
        if not self.max_score:
            return 0.0
        return round((self.score_obtained / self.max_score) * 100.0, 2)

    def clean(self):
        if (
            self.score_obtained is not None
            and self.max_score is not None
            and self.score_obtained > self.max_score
        ):
            raise ValidationError("Score obtained cannot exceed maximum score.")

    def __str__(self):
        return f"{self.subject.code}: {self.title} ({self.score_obtained}/{self.max_score})"


class AttendanceRecord(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        EXCUSED = "excused", "Excused"

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    date = models.DateField()
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PRESENT,
    )

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "date"],
                name="unique_attendance_per_subject_date",
            )
        ]

    def __str__(self):
        return f"{self.subject.code} ({self.date}): {self.get_status_display()}"


class PredictionLog(models.Model):
    class Risk(models.TextChoices):
        STRONG = "strong", "Strong"
        ON_TRACK = "on_track", "On Track"
        NEEDS_ATTENTION = "needs_attention", "Needs Attention"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="predictions",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="predictions",
    )
    attendance_pct = models.FloatField()
    midsem_pct = models.FloatField()
    assignment_pct = models.FloatField()
    study_hours_per_day = models.FloatField()
    previous_cpi = models.FloatField()
    predicted_score = models.FloatField()
    pass_probability = models.FloatField(default=0.0)
    risk_level = models.CharField(max_length=20, choices=Risk.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        label = self.subject.code if self.subject else "General"
        return f"{self.user.username} · {label}: {self.predicted_score:.1f}%"
