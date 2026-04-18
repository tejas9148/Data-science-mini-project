from __future__ import annotations

from collections import Counter
from typing import Iterable

import numpy as np
import pandas as pd


def split_skills(skill_text: str) -> list[str]:
    if not isinstance(skill_text, str):
        return []
    return [skill.strip().lower() for skill in skill_text.split(",") if skill.strip()]


def load_dataset(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["required_skills"] = df["required_skills"].fillna("")
    df["job_title"] = df["job_title"].fillna("Unknown")
    df["industry"] = df["industry"].fillna("Unknown")
    df["company_size"] = df["company_size"].fillna("M")
    df["years_experience"] = pd.to_numeric(df["years_experience"], errors="coerce")
    df["salary_usd"] = pd.to_numeric(df["salary_usd"], errors="coerce")
    df["remote_ratio"] = pd.to_numeric(df["remote_ratio"], errors="coerce")

    # Used by both visual analytics and prediction features.
    df["skill_count"] = df["required_skills"].apply(lambda x: len(split_skills(x)))
    return df


def _to_chart_items(series: pd.Series) -> list[dict[str, object]]:
    return [{"label": str(k), "value": int(v)} for k, v in series.items()]


def compute_overview(df: pd.DataFrame) -> dict[str, object]:
    clean_df = df.dropna(subset=["salary_usd"])

    total_jobs = int(len(df))
    average_salary = float(clean_df["salary_usd"].mean())
    remote_job_percentage = float((df["remote_ratio"].fillna(0) > 0).mean() * 100.0)

    industry_distribution = (
        df["industry"].value_counts().head(10)
    )

    return {
        "total_jobs": total_jobs,
        "average_salary": round(average_salary, 2),
        "remote_job_percentage": round(remote_job_percentage, 2),
        "industry_distribution": _to_chart_items(industry_distribution),
    }


def get_top_skills(df: pd.DataFrame, top_n: int = 15) -> dict[str, object]:
    skill_counter: Counter[str] = Counter()
    for skill_text in df["required_skills"]:
        skill_counter.update(split_skills(skill_text))

    top_skills = skill_counter.most_common(top_n)
    return {
        "items": [{"label": skill.title(), "value": count} for skill, count in top_skills]
    }


def get_top_roles(df: pd.DataFrame, top_n: int = 12) -> dict[str, object]:
    top_roles = df["job_title"].value_counts().head(top_n)
    return {"items": _to_chart_items(top_roles)}


def get_salary_insights(df: pd.DataFrame) -> dict[str, object]:
    salary_series = df["salary_usd"].dropna()

    counts, bin_edges = np.histogram(salary_series, bins=24)
    histogram = {
        "bins": [round(float(edge), 2) for edge in bin_edges[:-1]],
        "counts": [int(v) for v in counts],
    }

    scatter_df = df[["years_experience", "salary_usd"]].dropna().sample(
        n=min(1500, len(df)),
        random_state=42,
    )
    scatter = {
        "points": [
            {
                "x": float(row["years_experience"]),
                "y": float(row["salary_usd"]),
            }
            for _, row in scatter_df.iterrows()
        ]
    }

    top_industries = df["industry"].value_counts().head(10).index
    industry_subset = df[df["industry"].isin(top_industries)]
    industry_salary = (
        industry_subset.groupby("industry", as_index=False)["salary_usd"]
        .median()
        .sort_values("salary_usd", ascending=False)
    )

    salary_by_industry = {
        "labels": industry_salary["industry"].tolist(),
        "values": [round(float(v), 2) for v in industry_salary["salary_usd"].tolist()],
    }

    return {
        "histogram": histogram,
        "scatter": scatter,
        "salary_by_industry": salary_by_industry,
    }


def recommend_skills(df: pd.DataFrame, user_skills: Iterable[str], top_n: int = 10) -> list[dict[str, object]]:
    normalized_input = {skill.strip().lower() for skill in user_skills if str(skill).strip()}

    if not normalized_input:
        return []

    all_skill_sets = df["required_skills"].apply(lambda x: set(split_skills(x)))
    mask = all_skill_sets.apply(lambda skills: len(skills.intersection(normalized_input)) > 0)

    filtered = df[mask] if mask.any() else df

    counter: Counter[str] = Counter()
    for skill_text in filtered["required_skills"]:
        for skill in split_skills(skill_text):
            if skill not in normalized_input:
                counter[skill] += 1

    return [
        {"label": skill.title(), "value": count}
        for skill, count in counter.most_common(top_n)
    ]
