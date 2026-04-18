from flask import Flask, jsonify, render_template, request

from data_service import (
    compute_overview,
    get_salary_insights,
    get_top_roles,
    get_top_skills,
    load_dataset,
    recommend_skills,
)
from model_service import ensure_model_ready, predict_salary_class

app = Flask(__name__)
DATA_PATH = "ai_job_dataset1.csv"

df = load_dataset(DATA_PATH)
ensure_model_ready(df)


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/overview")
def api_overview():
    return jsonify(compute_overview(df))


@app.get("/api/skills")
def api_skills():
    top_n = int(request.args.get("top_n", 15))
    return jsonify(get_top_skills(df, top_n=top_n))


@app.get("/api/roles")
def api_roles():
    top_n = int(request.args.get("top_n", 12))
    return jsonify(get_top_roles(df, top_n=top_n))


@app.get("/api/salary-insights")
def api_salary_insights():
    return jsonify(get_salary_insights(df))


@app.post("/predict")
def predict():
    payload = request.get_json(silent=True) or {}

    required_fields = ["years_experience", "skill_count", "remote_ratio", "company_size"]
    missing = [field for field in required_fields if field not in payload]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    try:
        model_input = {
            "years_experience": float(payload["years_experience"]),
            "skill_count": int(payload["skill_count"]),
            "remote_ratio": float(payload["remote_ratio"]),
            "company_size": str(payload["company_size"]).strip().upper(),
        }
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid input types. Please send valid numeric values and company size."}), 400

    if model_input["company_size"] not in {"S", "M", "L"}:
        return jsonify({"error": "company_size must be one of: S, M, L."}), 400

    result = predict_salary_class(model_input)
    return jsonify(result)


@app.post("/api/recommend-skills")
def api_recommend_skills():
    payload = request.get_json(silent=True) or {}
    user_skills = payload.get("skills", [])

    if isinstance(user_skills, str):
        user_skills = [item.strip() for item in user_skills.split(",") if item.strip()]

    if not isinstance(user_skills, list):
        return jsonify({"error": "skills must be a list or comma-separated string."}), 400

    recommendations = recommend_skills(df, user_skills=user_skills, top_n=10)
    return jsonify({"input_skills": user_skills, "recommendations": recommendations})


if __name__ == "__main__":
    app.run(debug=True)
