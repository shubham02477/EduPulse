from django import forms

from apps.academics.models import Subject


class PredictionForm(forms.Form):
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        required=False,
        empty_label="Overall / General prediction",
    )
    attendance_pct = forms.FloatField(
        label="Attendance (%)",
        min_value=0,
        max_value=100,
        initial=82,
        widget=forms.NumberInput(attrs={"step": "0.5", "min": 0, "max": 100}),
    )
    midsem_pct = forms.FloatField(
        label="Mid-Sem Score (%)",
        min_value=0,
        max_value=100,
        initial=70,
        widget=forms.NumberInput(attrs={"step": "0.5", "min": 0, "max": 100}),
    )
    assignment_pct = forms.FloatField(
        label="Assignments & Labs (%)",
        min_value=0,
        max_value=100,
        initial=78,
        widget=forms.NumberInput(attrs={"step": "0.5", "min": 0, "max": 100}),
    )
    study_hours_per_day = forms.FloatField(
        label="Daily Study Hours",
        min_value=0,
        max_value=16,
        initial=3.0,
        widget=forms.NumberInput(attrs={"step": "0.5", "min": 0, "max": 16}),
    )
    previous_cpi = forms.FloatField(
        label="Previous CPI (0–10)",
        min_value=0,
        max_value=10,
        initial=7.0,
        widget=forms.NumberInput(attrs={"step": "0.1", "min": 0, "max": 10}),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None and user.is_authenticated:
            self.fields["subject"].queryset = Subject.objects.filter(user=user)
