"""Seasonal crop extraction and classification for OptiCrop."""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from utils.data_loader import FEATURE_COLUMNS, load_dataset
from utils.model_service import recommend_crops

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"

# Agricultural season mapping (Indian cropping calendar + temperate zones)
CROP_SEASONS: dict[str, list[str]] = {
    "kharif": [
        "rice",
        "maize",
        "cotton",
        "jute",
        "mungbean",
        "mothbeans",
        "kidneybeans",
        "pigeonpeas",
        "watermelon",
        "muskmelon",
        "papaya",
    ],
    "rabi": [
        "chickpea",
        "lentil",
        "blackgram",
        "grapes",
        "apple",
        "pomegranate",
    ],
    "zaid": [
        "watermelon",
        "muskmelon",
        "mungbean",
        "maize",
        "papaya",
    ],
    "perennial": [
        "coconut",
        "coffee",
        "mango",
        "banana",
        "orange",
        "grapes",
        "pomegranate",
        "apple",
    ],
}

SEASON_INFO = {
    "kharif": {
        "name": "Kharif (Monsoon)",
        "months": "June – October",
        "description": "Monsoon season with high rainfall and warm temperatures. Ideal for rice, cotton, and pulses.",
        "temp_range": (20, 35),
        "rainfall_range": (150, 400),
        "humidity_range": (70, 95),
    },
    "rabi": {
        "name": "Rabi (Winter)",
        "months": "October – March",
        "description": "Cooler, drier season suited to wheat, chickpea, lentil, and orchard crops.",
        "temp_range": (10, 25),
        "rainfall_range": (40, 150),
        "humidity_range": (50, 75),
    },
    "zaid": {
        "name": "Zaid (Summer)",
        "months": "March – June",
        "description": "Short summer season between rabi harvest and kharif sowing. Melons and quick-maturing crops.",
        "temp_range": (25, 42),
        "rainfall_range": (20, 120),
        "humidity_range": (40, 70),
    },
    "perennial": {
        "name": "Perennial / Orchard",
        "months": "Year-round",
        "description": "Long-lived fruit and plantation crops with multi-season management.",
        "temp_range": (15, 35),
        "rainfall_range": (80, 350),
        "humidity_range": (55, 90),
    },
}


def extract_crops_by_season(season: str | None = None) -> dict:
    """Return crops grouped by season or filtered to one season."""
    season_key = season.strip().lower() if season else None

    if season_key and season_key not in CROP_SEASONS:
        raise ValueError(
            f"Unknown season '{season}'. Valid options: {', '.join(CROP_SEASONS)}"
        )

    available = set(load_dataset()["label"].unique())

    if season_key:
        crops = sorted(c for c in CROP_SEASONS[season_key] if c in available)
        return {
            "season": season_key,
            "info": SEASON_INFO[season_key],
            "crops": crops,
            "count": len(crops),
        }

    grouped = {}
    for key, crop_list in CROP_SEASONS.items():
        crops = sorted(c for c in crop_list if c in available)
        grouped[key] = {
            "info": SEASON_INFO[key],
            "crops": crops,
            "count": len(crops),
        }

    return {"seasons": grouped, "total_unique_crops": len(available)}


def infer_season_from_environment(data: dict) -> str:
    """Infer the most likely agricultural season from climate inputs."""
    temp = float(data["temperature"])
    rainfall = float(data["rainfall"])
    humidity = float(data["humidity"])

    scores = {}
    for season, info in SEASON_INFO.items():
        t_low, t_high = info["temp_range"]
        r_low, r_high = info["rainfall_range"]
        h_low, h_high = info["humidity_range"]

        temp_score = 1.0 if t_low <= temp <= t_high else max(0, 1 - min(abs(temp - t_low), abs(temp - t_high)) / 15)
        rain_score = 1.0 if r_low <= rainfall <= r_high else max(0, 1 - min(abs(rainfall - r_low), abs(rainfall - r_high)) / 100)
        hum_score = 1.0 if h_low <= humidity <= h_high else max(0, 1 - min(abs(humidity - h_low), abs(humidity - h_high)) / 25)

        scores[season] = round((temp_score + rain_score + hum_score) / 3, 3)

    return max(scores, key=scores.get)


def extract_seasonal_recommendations(data: dict, top_n: int = 5) -> dict:
    """Combine ML recommendations with seasonal crop filtering."""
    inferred_season = infer_season_from_environment(data)
    season_data = extract_crops_by_season(inferred_season)
    ml_result = recommend_crops(data, top_n=top_n)

    seasonal_crops = set(season_data["crops"])
    filtered_top = [
        item for item in ml_result["top_crops"]
        if item["crop"] in seasonal_crops
    ]

    if not filtered_top:
        filtered_top = ml_result["top_crops"][:3]

    primary = filtered_top[0]["crop"] if filtered_top else ml_result["recommended_crop"]

    return {
        "inferred_season": inferred_season,
        "season_info": season_data["info"],
        "seasonal_crops": season_data["crops"],
        "recommended_crop": primary,
        "confidence": filtered_top[0]["confidence"] if filtered_top else ml_result["confidence"],
        "ml_recommendation": ml_result["recommended_crop"],
        "ml_confidence": ml_result["confidence"],
        "seasonal_top_crops": filtered_top,
        "all_top_crops": ml_result["top_crops"],
    }


def extract_seasonal_profiles_from_data() -> dict:
    """Derive season-environment profiles from dataset cluster statistics."""
    df = load_dataset()
    profiles = {}

    for season, crops in CROP_SEASONS.items():
        subset = df[df["label"].isin(crops)]
        if subset.empty:
            continue

        profiles[season] = {
            "info": SEASON_INFO[season],
            "crop_count": int(subset["label"].nunique()),
            "sample_count": int(len(subset)),
            "crops": sorted(subset["label"].unique().tolist()),
            "averages": {
                col: round(float(subset[col].mean()), 2)
                for col in FEATURE_COLUMNS
            },
        }

    return profiles


def get_kmeans_seasonal_clusters() -> dict | None:
    """Load K-Means clusters if available and map dominant crops per cluster."""
    kmeans_path = MODELS_DIR / "kmeans_model.pkl"
    if not kmeans_path.exists():
        return None

    df = load_dataset()
    feature_cols = joblib.load(MODELS_DIR / "feature_columns.pkl")
    scaler = joblib.load(MODELS_DIR / "scaler.pkl")
    kmeans = joblib.load(kmeans_path)

    X_scaled = scaler.transform(df[feature_cols])
    clusters = kmeans.predict(X_scaled)

    cluster_summary = {}
    for cluster_id in sorted(set(clusters)):
        mask = clusters == cluster_id
        group = df[mask]
        dominant_crop = group["label"].value_counts().index[0]
        cluster_summary[int(cluster_id)] = {
            "dominant_crop": dominant_crop,
            "crop_distribution": group["label"].value_counts().head(5).to_dict(),
            "sample_count": int(mask.sum()),
            "averages": {
                col: round(float(group[col].mean()), 2)
                for col in FEATURE_COLUMNS
            },
        }

    return {"clusters": cluster_summary, "n_clusters": len(cluster_summary)}
