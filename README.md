# EduPulse — Student Performance Analyzer & Mini ML Study Tracker

EduPulse is a full-stack **Django + Pandas + NumPy + scikit-learn** web application built for diploma and college students to track subjects, marks, and attendance, visualize progress with **Chart.js**, and estimate exam readiness with an explainable machine learning predictor.

---

## Features

- **Subject & Curriculum Tracking (SQL / Django ORM)**
  - Add subjects by code, semester, credits, and target score with per-user uniqueness constraints.
  - Manage quizzes, assignments, lab practicals, mid-sem, and final exams with ownership checks and validation.
  - Log daily attendance (present/absent/excused) with automatic upsert per subject and date.
- **Pandas & NumPy Analytics Dashboard**
  - Overall average score, attendance percentage, weak-subject alerts, and Pearson correlation (`r`) between attendance and marks.
  - Interactive **Chart.js** charts for subject average vs. target and score trends over time.
- **CSV Import & Export**
  - Export all recorded assessments to CSV anytime.
  - Bulk-import assessments from UTF-8 CSV with strict column and score validation (invalid rows are safely skipped and counted).
- **Explainable ML Score Predictor (`scikit-learn`)**
  - Uses `StandardScaler` + `Ridge` regression (predicted final score %) and `LogisticRegression` (pass probability %).
  - Displays honest **hold-out 20% test split** metrics (`MAE`, `R²`, `Pass Accuracy`) and relative feature weights.
  - Generates practical study tips and stores prediction history for logged-in users.
- **Django Admin**
  - Customized admin panels for managing subjects, assessments, attendance logs, and prediction history.

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| Backend | Python 3.12+, Django 6.1, SQLite |
| Data Analysis | Pandas, NumPy |
| Machine Learning | scikit-learn (`Ridge`, `LogisticRegression`, `StandardScaler`) |
| Frontend | Django Templates, HTML5, CSS3, Vanilla JavaScript, Chart.js |

---

## Project Structure

```text
apps/
  accounts/     User registration, login, logout
  academics/    SQL models (Subject, Assessment, AttendanceRecord, PredictionLog), CRUD, CSV import/export, seed command
  analytics/    Pandas/NumPy analytics service, scikit-learn ML pipeline, dashboard & predictor views
config/         Django settings (.env support), root URLs, WSGI/ASGI
data/           Synthetic educational sample dataset (sample_student_outcomes.csv)
templates/      Responsive HTML templates
static/         CSS and Chart.js initialization script
```

---

## Run Locally

Open PowerShell in the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data
.\.venv\Scripts\python.exe manage.py runserver
```

Visit:
- **App:** <http://127.0.0.1:8000/>
- **Admin:** <http://127.0.0.1:8000/admin/>
- **Demo account** created by `seed_demo_data`:
  - Username: `demo_student`
  - Password: `EduPulse@123`

*(Or register your own fresh account at `/account/register/`.)*

---

## Run Tests & Checks

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

---

## CSV Import Format

Required headers (UTF-8 CSV):

```csv
subject_code,subject_name,semester,title,assessment_type,score_obtained,max_score,date,notes
4350702,Machine Learning,5,Unit 1 Quiz,quiz,16,20,2026-12-05,Revise gradient descent
```

Supported `assessment_type` values: `quiz`, `assignment`, `lab`, `mid_sem`, `final`.

---

## Notes on ML Data

The bundled dataset (`data/sample_student_outcomes.csv`) contains **400 synthetic student records** generated deterministically for educational demonstration and model evaluation. Predictions are meant as study-planning indicators, not guaranteed exam outcomes.

---

## Author

**Shubham Parmar** · Diploma in Computer Engineering, Government Polytechnic Ahmedabad
[GitHub](https://github.com/shubham02477) · [LinkedIn](https://www.linkedin.com/in/shubham-parmar-423a24423)
