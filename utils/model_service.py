"""ML inference and crop suitability scoring."""

from pathlib import Path

import joblib
import numpy as np
from scipy import stats

from utils.data_loader import FEATURE_COLUMNS

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"

_model = None
_scaler = None
_label_encoder = None
_crop_profiles = None


def _load_artifacts():
    global _model, _scaler, _label_encoder, _crop_profiles
    if _model is None:
        _model = joblib.load(MODELS_DIR / "crop_model.pkl")
        _scaler = joblib.load(MODELS_DIR / "scaler.pkl")
        _label_encoder = joblib.load(MODELS_DIR / "label_encoder.pkl")
        _crop_profiles = joblib.load(MODELS_DIR / "crop_profiles.pkl")
    return _model, _scaler, _label_encoder, _crop_profiles


def _prepare_features(data: dict) -> np.ndarray:
    features = np.array([[data[col] for col in FEATURE_COLUMNS]], dtype=float)
    return features


def recommend_crops(data: dict, top_n: int = 5) -> dict:
    """Scenario 1: Recommend best crops for given soil/climate conditions."""
    model, scaler, label_encoder, _ = _load_artifacts()
    features = _prepare_features(data)
    scaled = scaler.transform(features)

    prediction = model.predict(scaled)[0]
    probabilities = model.predict_proba(scaled)[0]
    classes = label_encoder.classes_

    ranked = sorted(
        zip(classes, probabilities),
        key=lambda item: item[1],
        reverse=True,
    )[:top_n]

    return {
        "recommended_crop": label_encoder.inverse_transform([prediction])[0],
        "confidence": round(float(probabilities[prediction]) * 100, 2),
        "top_crops": [
            {"crop": crop, "confidence": round(float(prob) * 100, 2)}
            for crop, prob in ranked
        ],
    }


def assess_crop_suitability(data: dict, target_crop: str) -> dict:
    """Scenario 2: Evaluate suitability of conditions for a specific crop."""
    model, scaler, label_encoder, profiles = _load_artifacts()
    target_crop = target_crop.strip().lower()

    if target_crop not in profiles:
        return {"error": f"Crop '{target_crop}' not found in dataset."}

    features = _prepare_features(data)
    scaled = scaler.transform(features)
    probabilities = model.predict_proba(scaled)[0]
    classes = list(label_encoder.classes_)
    crop_index = classes.index(target_crop)
    ml_confidence = float(probabilities[crop_index]) * 100

    profile = profiles[target_crop]
    parameter_scores = {}
    insights = []

    for param in FEATURE_COLUMNS:
        value = float(data[param])
        stats_info = profile[param]
        mean, std = stats_info["mean"], max(stats_info["std"], 1e-6)
        z_score = abs(value - mean) / std

        if z_score <= 1:
            score = 95 - z_score * 15
            status = "optimal"
        elif z_score <= 2:
            score = 75 - (z_score - 1) * 20
            status = "acceptable"
        else:
            score = max(30, 55 - (z_score - 2) * 10)
            status = "suboptimal"

        parameter_scores[param] = {
            "value": value,
            "optimal_range": f"{stats_info['min']:.1f} – {stats_info['max']:.1f}",
            "ideal_mean": round(mean, 2),
            "score": round(score, 1),
            "status": status,
        }

        if status == "suboptimal":
            if value < stats_info["min"]:
                insights.append(f"{param.upper() if len(param) <= 2 else param.title()} is below the ideal range for {target_crop}.")
            elif value > stats_info["max"]:
                insights.append(f"{param.upper() if len(param) <= 2 else param.title()} is above the ideal range for {target_crop}.")
            else:
                insights.append(f"{param.upper() if len(param) <= 2 else param.title()} deviates from optimal levels for {target_crop}.")

    env_score = round(np.mean([p["score"] for p in parameter_scores.values()]), 1)
    combined_score = round(env_score * 0.6 + ml_confidence * 0.4, 1)

    if combined_score >= 80:
        suitability = "Highly Suitable"
        productivity = "High productivity potential"
    elif combined_score >= 65:
        suitability = "Moderately Suitable"
        productivity = "Moderate productivity potential"
    elif combined_score >= 50:
        suitability = "Marginally Suitable"
        productivity = "Low to moderate productivity potential"
    else:
        suitability = "Not Suitable"
        productivity = "Low productivity potential — consider soil amendments or another crop"

    return {
        "crop": target_crop,
        "suitability": suitability,
        "combined_score": combined_score,
        "ml_confidence": round(ml_confidence, 2),
        "environmental_score": env_score,
        "productivity_potential": productivity,
        "parameter_scores": parameter_scores,
        "insights": insights if insights else [f"Conditions align well with historical {target_crop} cultivation patterns."],
        "sample_count": profile["count"],
    }


def get_available_crops() -> list[str]:
    _, _, label_encoder, _ = _load_artifacts()
    return sorted(label_encoder.classes_.tolist())


def get_crop_profiles() -> dict:
    _, _, _, profiles = _load_artifacts()
    return profiles
