import csv
import datetime
import io

import numpy as np
import pandas as pd

from apps.academics.models import Assessment, AttendanceRecord, Subject


def build_dashboard_analytics(user) -> dict:
    """Compute KPIs, subject summaries, trends, and alerts using Pandas & NumPy."""
    subjects = list(Subject.objects.filter(user=user))
    assessments = list(Assessment.objects.filter(subject__user=user).select_related("subject"))
    attendance = list(AttendanceRecord.objects.filter(subject__user=user).select_related("subject"))

    if not subjects:
        return {
            "has_data": False,
            "kpis": {
                "subject_count": 0,
                "assessment_count": 0,
                "avg_score": None,
                "attendance_pct": None,
                "weak_count": 0,
                "correlation": None,
            },
            "subject_rows": [],
            "weak_subjects": [],
            "chart_subjects": {"labels": [], "scores": [], "targets": [], "attendance": []},
            "chart_trend": {"labels": [], "scores": []},
            "recent_assessments": [],
        }

    subj_map = {s.id: s for s in subjects}

    if assessments:
        a_df = pd.DataFrame([
            {
                "subject_id": a.subject_id,
                "code": a.subject.code,
                "name": a.subject.name,
                "date": a.date,
                "type": a.assessment_type,
                "pct": a.percentage,
            }
            for a in assessments
        ])
    else:
        a_df = pd.DataFrame(columns=["subject_id", "code", "name", "date", "type", "pct"])

    if attendance:
        att_df = pd.DataFrame([
            {
                "subject_id": r.subject_id,
                "is_present": 1 if r.status in (AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.EXCUSED) else 0,
            }
            for r in attendance
        ])
    else:
        att_df = pd.DataFrame(columns=["subject_id", "is_present"])

    subject_rows = []
    corr_scores = []
    corr_att = []
    weak_subjects = []

    for s in subjects:
        s_scores = a_df.loc[a_df["subject_id"] == s.id, "pct"]
        avg_score = round(float(s_scores.mean()), 1) if not s_scores.empty else None
        assessment_count = int(len(s_scores))

        s_att = att_df.loc[att_df["subject_id"] == s.id, "is_present"]
        att_pct = round(float(s_att.mean() * 100.0), 1) if not s_att.empty else None

        if avg_score is not None and att_pct is not None:
            corr_scores.append(avg_score)
            corr_att.append(att_pct)

        needs_focus = (
            (avg_score is not None and avg_score < s.target_score)
            or (att_pct is not None and att_pct < 75.0)
        )
        row = {
            "id": s.id,
            "code": s.code,
            "name": s.name,
            "semester": s.semester,
            "credits": s.credits,
            "target_score": s.target_score,
            "avg_score": avg_score,
            "attendance_pct": att_pct,
            "assessment_count": assessment_count,
            "needs_focus": needs_focus,
        }
        subject_rows.append(row)
        if needs_focus:
            reasons = []
            if avg_score is not None and avg_score < s.target_score:
                gap = round(s.target_score - avg_score, 1)
                reasons.append(f"{gap}% below target ({s.target_score:.0f}%)")
            if att_pct is not None and att_pct < 75.0:
                reasons.append(f"Attendance {att_pct}% (< 75%)")
            weak_subjects.append({**row, "reasons": " · ".join(reasons)})

    overall_avg = round(float(a_df["pct"].mean()), 1) if not a_df.empty else None
    overall_att = round(float(att_df["is_present"].mean() * 100.0), 1) if not att_df.empty else None

    correlation = None
    if len(corr_scores) >= 2 and np.std(corr_scores) > 0 and np.std(corr_att) > 0:
        correlation = round(float(np.corrcoef(corr_att, corr_scores)[0, 1]), 2)

    if not a_df.empty:
        trend_df = a_df.groupby("date", as_index=False)["pct"].mean().sort_values("date")
        trend_labels = [d.strftime("%d %b") for d in trend_df["date"]]
        trend_scores = [round(float(v), 1) for v in trend_df["pct"]]
    else:
        trend_labels, trend_scores = [], []

    # Build quick prefill defaults for predictor from user's own data
    midsem_rows = a_df.loc[a_df["type"] == Assessment.Type.MID_SEM, "pct"]
    assign_rows = a_df.loc[a_df["type"].isin([Assessment.Type.ASSIGNMENT, Assessment.Type.LAB]), "pct"]

    return {
        "has_data": True,
        "kpis": {
            "subject_count": len(subjects),
            "assessment_count": len(assessments),
            "avg_score": overall_avg,
            "attendance_pct": overall_att,
            "weak_count": len(weak_subjects),
            "correlation": correlation,
        },
        "defaults": {
            "attendance_pct": overall_att if overall_att is not None else 80.0,
            "midsem_pct": round(float(midsem_rows.mean()), 1) if not midsem_rows.empty else (overall_avg or 70.0),
            "assignment_pct": round(float(assign_rows.mean()), 1) if not assign_rows.empty else (overall_avg or 75.0),
        },
        "subject_rows": subject_rows,
        "weak_subjects": weak_subjects,
        "chart_subjects": {
            "labels": [r["name"] for r in subject_rows],
            "scores": [r["avg_score"] if r["avg_score"] is not None else 0 for r in subject_rows],
            "targets": [r["target_score"] for r in subject_rows],
            "attendance": [r["attendance_pct"] if r["attendance_pct"] is not None else 0 for r in subject_rows],
        },
        "chart_trend": {
            "labels": trend_labels,
            "scores": trend_scores,
        },
        "recent_assessments": assessments[:8],
    }


def export_assessments_csv(user) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow([
        "subject_code",
        "subject_name",
        "semester",
        "title",
        "assessment_type",
        "score_obtained",
        "max_score",
        "percentage",
        "date",
        "notes",
    ])
    for item in Assessment.objects.filter(subject__user=user).select_related("subject"):
        writer.writerow([
            item.subject.code,
            item.subject.name,
            item.subject.semester,
            item.title,
            item.assessment_type,
            item.score_obtained,
            item.max_score,
            item.percentage,
            item.date.isoformat(),
            item.notes,
        ])
    return buffer.getvalue()


REQUIRED_COLUMNS = {
    "subject_code",
    "subject_name",
    "title",
    "assessment_type",
    "score_obtained",
    "max_score",
    "date",
}


def import_assessments_csv(user, uploaded_file):
    try:
        raw = uploaded_file.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        return 0, 0, "Could not read CSV file. Please upload a UTF-8 encoded CSV."

    reader = csv.DictReader(io.StringIO(raw))
    if not reader.fieldnames or not REQUIRED_COLUMNS.issubset({f.strip() for f in reader.fieldnames}):
        missing = ", ".join(sorted(REQUIRED_COLUMNS - set(reader.fieldnames or [])))
        return 0, 0, f"Missing required CSV column(s): {missing}"

    valid_types = set(Assessment.Type.values)
    created = 0
    skipped = 0

    for row in reader:
        try:
            code = (row.get("subject_code") or "").strip().upper()
            name = (row.get("subject_name") or "").strip()
            title = (row.get("title") or "").strip()
            a_type = (row.get("assessment_type") or "").strip().lower()
            score = float(row.get("score_obtained") or "")
            max_score = float(row.get("max_score") or "")
            date_val = datetime.date.fromisoformat((row.get("date") or "").strip())
            sem_raw = (row.get("semester") or "5").strip()
            semester = max(1, min(8, int(sem_raw))) if sem_raw.isdigit() else 5

            if not code or not name or not title or a_type not in valid_types:
                skipped += 1
                continue
            if max_score <= 0 or score < 0 or score > max_score:
                skipped += 1
                continue

            subject, _ = Subject.objects.get_or_create(
                user=user,
                code=code,
                defaults={"name": name, "semester": semester},
            )
            Assessment.objects.create(
                subject=subject,
                title=title,
                assessment_type=a_type,
                score_obtained=score,
                max_score=max_score,
                date=date_val,
                notes=(row.get("notes") or "").strip(),
            )
            created += 1
        except (ValueError, TypeError):
            skipped += 1

    return created, skipped, None
