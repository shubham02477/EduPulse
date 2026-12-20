from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from apps.analytics.services import export_assessments_csv, import_assessments_csv

from .forms import AssessmentForm, AttendanceForm, CsvImportForm, SubjectForm
from .models import Assessment, AttendanceRecord, Subject


@login_required
def subject_list(request):
    if request.method == "POST":
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save(commit=False)
            subject.user = request.user
            try:
                subject.save()
                messages.success(request, f"Added subject {subject.code}.")
                return redirect("academics:subjects")
            except IntegrityError:
                form.add_error("code", "You already have a subject with this code.")
    else:
        form = SubjectForm()
    subjects = Subject.objects.filter(user=request.user)
    return render(request, "academics/subjects.html", {"form": form, "subjects": subjects})


@login_required
def subject_delete(request, pk):
    if request.method == "POST":
        subject = get_object_or_404(Subject, pk=pk, user=request.user)
        subject.delete()
        messages.success(request, f"Removed subject {subject.code}.")
    return redirect("academics:subjects")


@login_required
def assessment_list(request):
    user_subjects = Subject.objects.filter(user=request.user)
    if request.method == "POST":
        form = AssessmentForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Assessment saved.")
            return redirect("academics:assessments")
    else:
        form = AssessmentForm(user=request.user)

    assessments = Assessment.objects.filter(subject__user=request.user).select_related("subject")
    query = request.GET.get("q", "").strip()
    subject_id = request.GET.get("subject", "").strip()
    a_type = request.GET.get("type", "").strip()
    if query:
        assessments = assessments.filter(
            Q(title__icontains=query) | Q(subject__name__icontains=query) | Q(subject__code__icontains=query)
        )
    if subject_id.isdigit():
        assessments = assessments.filter(subject_id=int(subject_id))
    if a_type in Assessment.Type.values:
        assessments = assessments.filter(assessment_type=a_type)

    return render(request, "academics/assessments.html", {
        "form": form,
        "csv_form": CsvImportForm(),
        "assessments": assessments,
        "subjects": user_subjects,
        "types": Assessment.Type.choices,
        "selected_subject": subject_id,
        "selected_type": a_type,
    })


@login_required
def assessment_delete(request, pk):
    if request.method == "POST":
        item = get_object_or_404(Assessment, pk=pk, subject__user=request.user)
        item.delete()
        messages.success(request, "Assessment deleted.")
    return redirect("academics:assessments")


@login_required
def assessment_export(request):
    csv_text = export_assessments_csv(request.user)
    response = HttpResponse(csv_text, content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="edupulse_assessments.csv"'
    return response


@login_required
def assessment_import(request):
    if request.method != "POST":
        return redirect("academics:assessments")
    form = CsvImportForm(request.POST, request.FILES)
    if not form.is_valid():
        for err in form.errors.get("csv_file", []):
            messages.error(request, err)
        return redirect("academics:assessments")
    created, skipped, error = import_assessments_csv(request.user, form.cleaned_data["csv_file"])
    if error:
        messages.error(request, error)
    else:
        messages.success(request, f"Imported {created} assessment(s). Skipped {skipped} invalid row(s).")
    return redirect("academics:assessments")


@login_required
def attendance_list(request):
    user_subjects = Subject.objects.filter(user=request.user)
    if request.method == "POST":
        form = AttendanceForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            _, created = AttendanceRecord.objects.update_or_create(
                subject=cd["subject"],
                date=cd["date"],
                defaults={"status": cd["status"]},
            )
            action = "logged" if created else "updated"
            messages.success(request, f"Attendance {action} for {cd['subject'].code} on {cd['date']}.")
            return redirect("academics:attendance")
    else:
        form = AttendanceForm(user=request.user)

    records = AttendanceRecord.objects.filter(subject__user=request.user).select_related("subject")
    subject_id = request.GET.get("subject", "").strip()
    if subject_id.isdigit():
        records = records.filter(subject_id=int(subject_id))

    return render(request, "academics/attendance.html", {
        "form": form,
        "records": records[:60],
        "subjects": user_subjects,
        "selected_subject": subject_id,
    })


@login_required
def attendance_delete(request, pk):
    if request.method == "POST":
        record = get_object_or_404(AttendanceRecord, pk=pk, subject__user=request.user)
        record.delete()
        messages.success(request, "Attendance record removed.")
    return redirect("academics:attendance")
