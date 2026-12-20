import json

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.academics.models import PredictionLog

from .forms import PredictionForm
from .ml import get_model_bundle, predict_outcome
from .services import build_dashboard_analytics


def landing(request):
    bundle = get_model_bundle()
    return render(request, "analytics/landing.html", {
        "metrics": {
            "mae": bundle.mae,
            "r2": bundle.r2,
            "pass_accuracy": bundle.pass_accuracy,
            "total_rows": bundle.train_size + bundle.test_size,
        },
    })


@login_required
def dashboard(request):
    analytics = build_dashboard_analytics(request.user)
    return render(request, "analytics/dashboard.html", {
        "analytics": analytics,
        "chart_subjects_json": json.dumps(analytics["chart_subjects"]),
        "chart_trend_json": json.dumps(analytics["chart_trend"]),
    })


def predict_view(request):
    result = None
    initial = {}
    if request.user.is_authenticated:
        analytics = build_dashboard_analytics(request.user)
        if analytics.get("has_data"):
            initial.update(analytics["defaults"])

    if request.method == "POST":
        form = PredictionForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            result = predict_outcome(
                attendance_pct=cd["attendance_pct"],
                midsem_pct=cd["midsem_pct"],
                assignment_pct=cd["assignment_pct"],
                study_hours_per_day=cd["study_hours_per_day"],
                previous_cpi=cd["previous_cpi"],
            )
            if request.user.is_authenticated:
                PredictionLog.objects.create(
                    user=request.user,
                    subject=cd.get("subject"),
                    attendance_pct=cd["attendance_pct"],
                    midsem_pct=cd["midsem_pct"],
                    assignment_pct=cd["assignment_pct"],
                    study_hours_per_day=cd["study_hours_per_day"],
                    previous_cpi=cd["previous_cpi"],
                    predicted_score=result["predicted_score"],
                    pass_probability=result["pass_probability"],
                    risk_level=result["risk_level"],
                )
    else:
        form = PredictionForm(initial=initial, user=request.user)

    bundle = get_model_bundle()
    history = (
        PredictionLog.objects.filter(user=request.user).select_related("subject")[:8]
        if request.user.is_authenticated
        else []
    )
    return render(request, "analytics/predict.html", {
        "form": form,
        "result": result,
        "history": history,
        "metrics": {
            "mae": bundle.mae,
            "r2": bundle.r2,
            "pass_accuracy": bundle.pass_accuracy,
            "train_size": bundle.train_size,
            "test_size": bundle.test_size,
            "feature_weights": bundle.feature_weights,
        },
    })
