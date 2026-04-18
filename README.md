# AI Job Market Skill Demand Analyzer Web App

This project is a full-stack web application built with Flask, HTML, CSS, JavaScript, and Chart.js.
It visualizes AI/Data Science job market trends and includes salary prediction and skill recommendation tools.

## Features

- Dashboard Overview
  - Total number of jobs
  - Average salary (USD)
  - Remote job percentage
  - Industry distribution
- Most Demanded Skills (bar chart)
- Most Demanded Job Roles (bar chart)
- Salary Analysis
  - Salary distribution histogram
  - Salary vs years of experience scatter plot
  - Salary comparison across industries
- Salary Prediction Tool (Flask API: /predict)
- Skill Recommendation Section

## Project Structure

- app.py: Flask application and API routes
- data_service.py: Dataset analytics and chart payload generation
- model_service.py: Model training/loading and prediction
- templates/index.html: Frontend HTML
- static/css/styles.css: Styles
- static/js/app.js: Frontend logic and Chart.js rendering
- artifacts/high_salary_model.joblib: Saved ML model artifact (auto-generated)

## API Endpoints

- GET /api/overview
- GET /api/skills?top_n=15
- GET /api/roles?top_n=12
- GET /api/salary-insights
- POST /predict
- POST /api/recommend-skills

## Setup and Run

1. Create and activate a virtual environment.

   Windows PowerShell:
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2. Install dependencies.

   pip install -r requirements.txt

3. Start the Flask app.

   python app.py

4. Open in browser.

   http://127.0.0.1:5000

## Prediction Input Example

POST /predict JSON body:

{
  "years_experience": 4,
  "skill_count": 6,
  "remote_ratio": 50,
  "company_size": "M"
}

Response:

{
  "prediction": 1,
  "label": "High Salary",
  "probability_high_salary": 0.7421
}

## Notes

- The model is trained automatically on first app startup and saved to artifacts/high_salary_model.joblib.
- The target high_salary is computed from median salary in model_service.py.
- The frontend is a single-page interface with sidebar navigation and dynamic section rendering.
