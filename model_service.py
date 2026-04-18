from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ARTIFACT_DIR = Path("artifacts")
MODEL_PATH = ARTIFACT_DIR / "high_salary_model.joblib"


def _prepare_training_data(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()
    data["salary_usd"] = pd.to_numeric(data["salary_usd"], errors="coerce")
    data["years_experience"] = pd.to_numeric(data["years_experience"], errors="coerce")
    data["remote_ratio"] = pd.to_numeric(data["remote_ratio"], errors="coerce")

    if "skill_count" not in data.columns:
        data["skill_count"] = data["required_skills"].fillna("").apply(
            lambda x: len([s.strip() for s in str(x).split(",") if s.strip()])
        )

    salary_median = data["salary_usd"].median()
    data["high_salary"] = (data["salary_usd"] >= salary_median).astype(int)
    return data


def train_and_save_model(df: pd.DataFrame) -> None:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    data = _prepare_training_data(df)

    feature_cols = ["years_experience", "skill_count", "remote_ratio", "company_size"]
    target_col = "high_salary"

    model_df = data[feature_cols + [target_col]].dropna(subset=[target_col]).copy()

    for col in ["years_experience", "skill_count", "remote_ratio"]:
        model_df[col] = pd.to_numeric(model_df[col], errors="coerce").fillna(model_df[col].median())

    model_df["company_size"] = model_df["company_size"].fillna("M").astype(str).str.upper()

    X = model_df[feature_cols]
    y = model_df[target_col]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), ["years_experience", "skill_count", "remote_ratio"]),
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["company_size"]),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", LogisticRegression(max_iter=2000, random_state=42)),
        ]
    )

    pipeline.fit(X, y)

    artifact = {
        "model": pipeline,
        "features": feature_cols,
        "target": target_col,
        "description": "Predicts high-salary AI/DS job category based on job profile inputs.",
    }

    joblib.dump(artifact, MODEL_PATH)


def ensure_model_ready(df: pd.DataFrame) -> None:
    if not MODEL_PATH.exists():
        train_and_save_model(df)


def load_model_artifact() -> dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model artifact not found. Start the app once to train the model.")
    return joblib.load(MODEL_PATH)


def predict_salary_class(input_data: dict[str, object]) -> dict[str, object]:
    artifact = load_model_artifact()
    model = artifact["model"]
    feature_cols = artifact["features"]

    input_df = pd.DataFrame([input_data])[feature_cols].copy()
    input_df["years_experience"] = pd.to_numeric(input_df["years_experience"], errors="coerce").fillna(0.0)
    input_df["skill_count"] = pd.to_numeric(input_df["skill_count"], errors="coerce").fillna(0).astype(int)
    input_df["remote_ratio"] = pd.to_numeric(input_df["remote_ratio"], errors="coerce").fillna(0.0)
    input_df["company_size"] = input_df["company_size"].astype(str).str.upper().replace({"": "M"})

    pred = int(model.predict(input_df)[0])
    proba = float(model.predict_proba(input_df)[0][1])

    return {
        "prediction": pred,
        "label": "High Salary" if pred == 1 else "Low Salary",
        "probability_high_salary": round(proba, 4),
    }
