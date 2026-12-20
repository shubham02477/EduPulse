from django import forms
from django.utils import timezone

from .models import Assessment, AttendanceRecord, Subject


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ("code", "name", "semester", "credits", "target_score")
        widgets = {
            "code": forms.TextInput(attrs={"placeholder": "e.g., 4350702"}),
            "name": forms.TextInput(attrs={"placeholder": "e.g., Machine Learning"}),
            "semester": forms.NumberInput(attrs={"min": 1, "max": 8}),
            "credits": forms.NumberInput(attrs={"min": 1, "max": 10}),
            "target_score": forms.NumberInput(attrs={"min": 35, "max": 100, "step": "1"}),
        }


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ("subject", "title", "assessment_type", "score_obtained", "max_score", "date", "notes")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g., Unit 2 Quiz"}),
            "score_obtained": forms.NumberInput(attrs={"min": 0, "step": "0.5"}),
            "max_score": forms.NumberInput(attrs={"min": 1, "step": "0.5"}),
            "date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2, "placeholder": "Optional notes or topics to revise"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["subject"].queryset = Subject.objects.filter(user=user)
        if not self.initial.get("date"):
            self.initial["date"] = timezone.localdate()


class AttendanceForm(forms.Form):
    subject = forms.ModelChoiceField(queryset=Subject.objects.none())
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    status = forms.ChoiceField(choices=AttendanceRecord.Status.choices, initial=AttendanceRecord.Status.PRESENT)

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["subject"].queryset = Subject.objects.filter(user=user)
        if not self.initial.get("date"):
            self.initial["date"] = timezone.localdate()


class CsvImportForm(forms.Form):
    csv_file = forms.FileField(
        label="Assessments CSV file",
        help_text="Columns required: subject_code, subject_name, title, assessment_type, score_obtained, max_score, date",
    )

    def clean_csv_file(self):
        uploaded = self.cleaned_data["csv_file"]
        if not uploaded.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please upload a .csv file.")
        if uploaded.size > 2 * 1024 * 1024:
            raise forms.ValidationError("CSV file must be smaller than 2 MB.")
        return uploaded
