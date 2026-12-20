from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from django.conf import settings
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS = [
    "attendance_pct",
    "midsem_pct",
    "assignment_pct",
    "study_hours_per_day",
    "previous_cpi",
]
TARGET_SCORE = "final_score_pct"
PASS_THRESHOLD = 40.0


@dataclass(frozen=True)
class ModelBundle:
    regressor: Pipeline
    classifier: Pipeline
    mae: float
    r2: float
    pass_accuracy: float
    train_size: int
    test_size: int
    feature_weights: dict[str, float]


def _dataset_path() -> Path:
    return Path(settings.DATA_DIR) / "sample_student_outcomes.csv"


def _load_or_generate_dataset() -> pd.DataFrame:
    path = _dataset_path()
    if path.is_file():
        return pd.read_csv(path)
    # Deterministic fallback so tests and fresh environments stay reproducible
    rng = np.random.default_rng(42)
    n = 400
    attendance = np.clip(rng.normal(78, 13, n), 35, 100)
    midsem = np.clip(rng.normal(64, 16, n), 15, 100)
    assignment = np.clip(rng.normal(74, 14, n), 20, 100)
    study_hours = np.clip(rng.normal(3.0, 1.4, n), 0.5, 8.0)
    prev_cpi = np.clip(rng.normal(7.0, 1.2, n), 3.5, 9.8)
    noise = rng.normal(0, 4.2, n)
    final_score = np.clip(
        0.18 * attendance
        + 0.40 * midsem
        + 0.20 * assignment
        + 3.2 * study_hours
        + 1.6 * prev_cpi
        - 11.0
        + noise,
        10,
        100,
    )
    return pd.DataFrame({
        "attendance_pct": np.round(attendance, 1),
        "midsem_pct": np.round(midsem, 1),
        "assignment_pct": np.round(assignment, 1),
        "study_hours_per_day": np.round(study_hours, 1),
        "previous_cpi": np.round(prev_cpi, 2),
        "final_score_pct": np.round(final_score, 1),
    })


@lru_cache(maxsize=1)
def get_model_bundle() -> ModelBundle:
    """Train and cache Ridge regression + Logistic pass classifier with hold-out metrics."""
    df = _load_or_generate_dataset()
    X = df[FEATURE_COLUMNS]
    y_score = df[TARGET_SCORE]
    y_pass = (y_score >= PASS_THRESHOLD).astype(int)

    X_train, X_test, y_score_train, y_score_test, y_pass_train, y_pass_test = train_test_split(
        X, y_score, y_pass, test_size=0.2, random_state=42
    )

    regressor = Pipeline([
        ("scaler", StandardScaler()),
        ("model", Ridge(alpha=1.0)),
    ])
    regressor.fit(X_train, y_score_train)
    score_preds = np.clip(regressor.predict(X_test), 0, 100)

    classifier = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000)),
    ])
    classifier.fit(X_train, y_pass_train)
    pass_preds = classifier.predict(X_test)

    coefs = regressor.named_steps["model"].coef_
    abs_sum = float(np.sum(np.abs(coefs))) or 1.0
    labels = {
        "attendance_pct": "Attendance",
        "midsem_pct": "Mid-Sem Exam",
        "assignment_pct": "Assignments & Labs",
        "study_hours_per_day": "Study Hours",
        "previous_cpi": "Previous CPI",
    }
    weights = {
        labels[col]: round((abs(float(w)) / abs_sum) * 100.0, 1)
        for col, w in zip(FEATURE_COLUMNS, coefs)
    }

    return ModelBundle(
        regressor=regressor,
        classifier=classifier,
        mae=round(float(mean_absolute_error(y_score_test, score_preds)), 2),
        r2=round(float(r2_score(y_score_test, score_preds)), 3),
        pass_accuracy=round(float(accuracy_score(y_pass_test, pass_preds)) * 100.0, 1),
        train_size=len(X_train),
        test_size=len(X_test),
        feature_weights=weights,
    )


def predict_outcome(
    attendance_pct: float,
    midsem_pct: float,
    assignment_pct: float,
    study_hours_per_day: float,
    previous_cpi: float,
) -> dict:
    bundle = get_model_bundle()
    sample = pd.DataFrame([{
        "attendance_pct": float(attendance_pct),
        "midsem_pct": float(midsem_pct),
        "assignment_pct": float(assignment_pct),
        "study_hours_per_day": float(study_hours_per_day),
        "previous_cpi": float(previous_cpi),
    }])

    predicted_score = float(np.clip(bundle.regressor.predict(sample)[0], 0.0, 100.0))
    pass_prob = float(bundle.classifier.predict_proba(sample)[0][1]) * 100.0

    if predicted_score >= 75 and attendance_pct >= 75:
        risk_level = "strong"
        risk_label = "Strong"
    elif predicted_score >= 55 and pass_prob >= 75:
        risk_level = "on_track"
        risk_label = "On Track"
    else:
        risk_level = "needs_attention"
        risk_label = "Needs Attention"

    tips = []
    if attendance_pct < 75:
        tips.append("Bring attendance above 75% to stay exam-eligible and keep up with lectures.")
    if midsem_pct < 60:
        tips.append("Re-solve mid-sem mistakes and practice past GTU question papers for weak units.")
    if assignment_pct < 70:
        tips.append("Complete lab manuals and assignments on time — internal marks strongly lift your final grade.")
    if study_hours_per_day < 2.5:
        tips.append("Aim for at least 2.5–3 focused study hours per day, mixing revision and problem solving.")
    if not tips:
        tips.append("Consistent performance across every factor — keep your revision schedule steady!")

    return {
        "predicted_score": round(predicted_score, 1),
        "pass_probability": round(pass_prob, 1),
        "risk_level": risk_level,
        "risk_label": risk_label,
        "tips": tips,
        "metrics": {
            "mae": bundle.mae,
            "r2": bundle.r2,
            "pass_accuracy": bundle.pass_accuracy,
            "train_size": bundle.train_size,
            "test_size": bundle.test_size,
            "feature_weights": bundle.feature_weights,
        },
    }
