# AI Job Market Skill Demand Analyzer Web App

A full-stack data science web application for exploring AI/Data Science hiring trends, salary patterns, and skill demand.

This project uses:

- **Backend:** Flask (Python)
- **Frontend:** HTML, CSS, JavaScript
- **Visualization:** Chart.js
- **ML:** scikit-learn + joblib artifact persistence

---

## Overview

The application provides an interactive dashboard to:

- summarize job-market KPIs,
- identify top skills and job roles,
- analyze salary behavior across experience and industries,
- estimate whether a candidate profile belongs to a high-salary segment,
- provide skill recommendations through an API route.

---

## Features

### 1) Dashboard Overview
- Total number of jobs
- Average salary (USD)
- Remote job percentage
- Industry distribution

### 2) Skill Demand Analysis
- Most demanded skills (bar chart)

### 3) Job Role Demand Analysis
- Most demanded job roles (bar chart)

### 4) Salary Analysis
- Salary distribution histogram
- Salary vs years of experience scatter plot
- Salary comparison across industries

### 5) Salary Prediction Tool
- API endpoint: `POST /predict`
- Predicts high-salary class and probability

### 6) Skill Recommendation
- API endpoint: `POST /api/recommend-skills`

---

## Project Structure

```text
.
├── app.py                               # Flask app and API routes
├── data_service.py                      # Dataset analytics + chart payload generation
├── model_service.py                     # Model training/loading + prediction logic
├── templates/
│   └── index.html                       # Main frontend page
├── static/
│   ├── css/
│   │   └── styles.css                   # Styling
│   └── js/
│       └── app.js                       # Frontend logic + Chart.js rendering
├── artifacts/
│   └── high_salary_model.joblib         # Saved ML model artifact (auto-generated)
└── README.md
```

---

## API Endpoints

### `GET /api/overview`
Returns dashboard-level summary metrics.

### `GET /api/skills?top_n=15`
Returns top demanded skills.

- Query param: `top_n` (optional integer)

### `GET /api/roles?top_n=12`
Returns top demanded job roles.

- Query param: `top_n` (optional integer)

### `GET /api/salary-insights`
Returns salary analysis payloads used by charts.

### `POST /predict`
Predicts high-salary class using profile inputs.

### `POST /api/recommend-skills`
Returns skill recommendations based on request input.

---

## Setup and Run (Windows / PowerShell)

### 1. Create virtual environment
```powershell
python -m venv .venv
```

### 2. Activate virtual environment
```powershell
.\.venv\Scripts\Activate.ps1
```

If blocked by execution policy:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies
```powershell
pip install -r requirements.txt
```

### 4. Run application
```powershell
python app.py
```

### 5. Open in browser
`http://127.0.0.1:5000`

---

## Prediction Input Example

### Request (`POST /predict`)
```json
{
  "years_experience": 4,
  "skill_count": 6,
  "remote_ratio": 50,
  "company_size": "M"
}
```

### Example Response
```json
{
  "prediction": 1,
  "label": "High Salary",
  "probability_high_salary": 0.7421
}
```

---

## Model Notes

- The model is trained automatically on first app startup.
- Trained artifact is saved to: `artifacts/high_salary_model.joblib`.
- `high_salary` target is derived from median salary logic in `model_service.py`.
- If the artifact is removed, it is regenerated at next startup.

---

## Frontend Notes

- Single-page interface with sidebar navigation.
- Sections are rendered dynamically.
- Charts are populated from Flask API responses.

---

## Troubleshooting

### App does not start
- Confirm virtual environment is active.
- Reinstall dependencies:
```powershell
pip install -r requirements.txt --upgrade
```

### Prediction errors
- Check request JSON fields and data types.
- Remove model artifact and restart:
```powershell
Remove-Item .\artifacts\high_salary_model.joblib
python app.py
```

### Charts not visible
- Open browser DevTools Console for JS errors.
- Check failed API requests in Network tab.
- Verify endpoint names in `static/js/app.js` and `app.py`.

---

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Then open: `http://127.0.0.1:5000`