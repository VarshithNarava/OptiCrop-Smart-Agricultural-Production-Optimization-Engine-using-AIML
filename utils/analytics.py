"""Scenario 3: Research and policy analytics."""

import base64
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

from utils.data_loader import FEATURE_COLUMNS, load_dataset

CHARTS_DIR = Path(__file__).resolve().parent.parent / "static" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="husl")


def _fig_to_base64(fig) -> str:
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=120, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")


def get_dataset_summary() -> dict:
    """High-level dataset statistics for researchers."""
    df = load_dataset()
    summary = {
        "total_samples": len(df),
        "total_crops": df["label"].nunique(),
        "crops": sorted(df["label"].unique().tolist()),
        "feature_stats": {},
        "crop_distribution": df["label"].value_counts().to_dict(),
    }

    for col in FEATURE_COLUMNS:
        summary["feature_stats"][col] = {
            "mean": round(float(df[col].mean()), 2),
            "std": round(float(df[col].std()), 2),
            "min": round(float(df[col].min()), 2),
            "max": round(float(df[col].max()), 2),
        }

    return summary


def get_crop_environment_profiles() -> dict:
    """Per-crop environmental profiles for policy analysis."""
    df = load_dataset()
    profiles = {}
    for crop, group in df.groupby("label"):
        profiles[crop] = {
            col: {
                "mean": round(float(group[col].mean()), 2),
                "std": round(float(group[col].std()), 2),
            }
            for col in FEATURE_COLUMNS
        }
    return profiles


def get_correlation_analysis() -> dict:
    """Correlation matrix between environmental factors."""
    df = load_dataset()
    corr = df[FEATURE_COLUMNS].corr().round(3)
    return corr.to_dict()


def get_npk_yield_insights() -> list[dict]:
    """NPK relationship insights across crop categories."""
    df = load_dataset()
    insights = []

    for nutrient in ["N", "P", "K"]:
        by_crop = df.groupby("label")[nutrient].mean().sort_values(ascending=False)
        highest = by_crop.index[0]
        lowest = by_crop.index[-1]
        insights.append({
            "nutrient": nutrient,
            "highest_demand_crop": highest,
            "highest_mean": round(float(by_crop.iloc[0]), 1),
            "lowest_demand_crop": lowest,
            "lowest_mean": round(float(by_crop.iloc[-1]), 1),
        })

    return insights


def generate_research_charts() -> dict:
    """Generate matplotlib/seaborn charts for the research dashboard."""
    df = load_dataset()
    charts = {}

    fig, ax = plt.subplots(figsize=(10, 6))
    crop_counts = df["label"].value_counts()
    sns.barplot(x=crop_counts.values, y=crop_counts.index, ax=ax, hue=crop_counts.index, legend=False)
    ax.set_title("Crop Distribution in Dataset", fontsize=14, fontweight="bold")
    ax.set_xlabel("Sample Count")
    ax.set_ylabel("Crop")
    charts["crop_distribution"] = _fig_to_base64(fig)

    fig, ax = plt.subplots(figsize=(8, 6))
    corr = df[FEATURE_COLUMNS].corr()
    sns.heatmap(corr, annot=True, cmap="RdYlGn", center=0, ax=ax, fmt=".2f")
    ax.set_title("Environmental Factor Correlations", fontsize=14, fontweight="bold")
    charts["correlation_heatmap"] = _fig_to_base64(fig)

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    for idx, nutrient in enumerate(["N", "P", "K"]):
        sns.boxplot(data=df, x="label", y=nutrient, ax=axes[idx])
        axes[idx].set_title(f"{nutrient} Levels by Crop", fontweight="bold")
        axes[idx].tick_params(axis="x", rotation=90)
    top_crops = df["label"].value_counts().head(5).index
    climate_df = df[df["label"].isin(top_crops)]
    sns.scatterplot(
        data=climate_df, x="temperature", y="humidity", hue="label", ax=axes[3], alpha=0.7
    )
    axes[3].set_title("Temperature vs Humidity (Top 5 Crops)", fontweight="bold")
    fig.tight_layout()
    charts["npk_climate_analysis"] = _fig_to_base64(fig)

    fig, ax = plt.subplots(figsize=(10, 6))
    climate_means = df.groupby("label")[["temperature", "humidity", "rainfall"]].mean()
    climate_means.plot(kind="bar", ax=ax, width=0.8)
    ax.set_title("Average Climate Conditions by Crop", fontsize=14, fontweight="bold")
    ax.set_xlabel("Crop")
    ax.set_ylabel("Value")
    ax.tick_params(axis="x", rotation=90)
    ax.legend(["Temperature (°C)", "Humidity (%)", "Rainfall (mm)"])
    charts["climate_by_crop"] = _fig_to_base64(fig)

    return charts


def get_sustainability_recommendations() -> list[dict]:
    """Policy-oriented resource optimization insights."""
    df = load_dataset()
    recommendations = []

    water_efficient = df.groupby("label")["rainfall"].mean().sort_values()
    recommendations.append({
        "category": "Water Efficiency",
        "title": "Low Rainfall Crops",
        "crops": water_efficient.head(5).index.tolist(),
        "detail": "Suitable for regions with limited rainfall or drought-prone areas.",
    })

    balanced_npk = df.copy()
    balanced_npk["npk_balance"] = balanced_npk[["N", "P", "K"]].std(axis=1)
    low_input = balanced_npk.groupby("label")["npk_balance"].mean().sort_values()
    recommendations.append({
        "category": "Resource Optimization",
        "title": "Balanced NPK Requirement",
        "crops": low_input.head(5).index.tolist(),
        "detail": "Crops with more balanced fertilizer needs — lower input costs.",
    })

    high_ph = df[df["ph"] > 7.0]["label"].value_counts().head(5)
    recommendations.append({
        "category": "Soil Adaptation",
        "title": "Alkaline Soil Tolerant",
        "crops": high_ph.index.tolist(),
        "detail": "Perform well under higher pH (alkaline) soil conditions.",
    })

    return recommendations
