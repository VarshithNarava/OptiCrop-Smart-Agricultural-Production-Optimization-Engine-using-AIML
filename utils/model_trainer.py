"""Model training, comparison, and evaluation for OptiCrop."""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    silhouette_score,
)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from utils.data_loader import FEATURE_COLUMNS
from utils.preprocessing import clean_dataset, encode_labels, scale_features

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def build_crop_profiles(df: pd.DataFrame) -> dict:
    """Build per-crop optimal ranges from training data."""
    profiles = {}
    for crop, group in df.groupby("label"):
        profiles[crop] = {"count": int(len(group))}
        for col in FEATURE_COLUMNS:
            profiles[crop][col] = {
                "mean": float(group[col].mean()),
                "std": float(group[col].std()),
                "min": float(group[col].min()),
                "max": float(group[col].max()),
            }
    return profiles


def get_classifier_candidates() -> dict:
    """Return supervised models to compare."""
    return {
        "knn": KNeighborsClassifier(n_neighbors=5, weights="distance"),
        "logistic_regression": LogisticRegression(
            max_iter=2000,
            random_state=42,
            solver="lbfgs",
        ),
        "decision_tree": DecisionTreeClassifier(
            max_depth=20,
            min_samples_split=5,
            random_state=42,
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1,
        ),
    }


def evaluate_kmeans_clustering(
    X_scaled: np.ndarray,
    y_encoded: np.ndarray,
    n_clusters: int | None = None,
) -> dict:
    """Evaluate K-Means on environmental features (unsupervised baseline)."""
    n_clusters = n_clusters or len(np.unique(y_encoded))
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(X_scaled)

    silhouette = float(silhouette_score(X_scaled, cluster_labels))

    cluster_map: dict[int, list[int]] = {}
    for idx, cluster_id in enumerate(cluster_labels):
        cluster_map.setdefault(int(cluster_id), []).append(int(y_encoded[idx]))

    dominant_by_cluster: dict[int, int] = {}
    for cluster_id in sorted(cluster_map):
        labels = cluster_map[cluster_id]
        dominant_by_cluster[cluster_id] = max(set(labels), key=labels.count)

    purity = float(
        np.mean([y_encoded[i] == dominant_by_cluster[cluster_labels[i]] for i in range(len(cluster_labels))])
    )

    return {
        "model": "kmeans",
        "n_clusters": n_clusters,
        "silhouette_score": round(silhouette, 4),
        "cluster_purity_proxy": round(purity, 4),
        "estimator": kmeans,
    }


def compare_models(
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[dict, dict, StandardScaler, LabelEncoder, pd.DataFrame]:
    """Train and compare all ML algorithms; return best classifier metrics."""
    df = clean_dataset()
    X = df[FEATURE_COLUMNS]
    y = df["label"]

    y_encoded, label_encoder = encode_labels(y)
    X_scaled, scaler = scale_features(X, fit=True)

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled,
        y_encoded,
        test_size=test_size,
        random_state=random_state,
        stratify=y_encoded,
    )

    comparison: dict[str, dict] = {}

    for name, model in get_classifier_candidates().items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_scaled, y_encoded, cv=5, scoring="accuracy")

        comparison[name] = {
            "accuracy": round(float(accuracy), 4),
            "cv_mean": round(float(cv_scores.mean()), 4),
            "cv_std": round(float(cv_scores.std()), 4),
            "report": classification_report(
                y_test,
                y_pred,
                target_names=label_encoder.classes_,
                output_dict=True,
            ),
            "estimator": model,
        }

    kmeans_result = evaluate_kmeans_clustering(X_scaled, y_encoded, n_clusters=len(label_encoder.classes_))
    comparison["kmeans"] = {
        "accuracy": kmeans_result["cluster_purity_proxy"],
        "cv_mean": kmeans_result["silhouette_score"],
        "cv_std": 0.0,
        "report": {
            "silhouette_score": kmeans_result["silhouette_score"],
            "cluster_purity_proxy": kmeans_result["cluster_purity_proxy"],
        },
        "estimator": kmeans_result["estimator"],
        "note": "Unsupervised clustering — silhouette & cluster purity reported instead of classification accuracy.",
    }

    supervised = {k: v for k, v in comparison.items() if k != "kmeans"}
    best_name = max(supervised, key=lambda key: supervised[key]["accuracy"])
    best_model = supervised[best_name]["estimator"]

    summary = {
        "best_model": best_name,
        "best_accuracy": supervised[best_name]["accuracy"],
        "comparison": {
            name: {
                "accuracy": metrics["accuracy"],
                "cv_mean": metrics["cv_mean"],
                "cv_std": metrics["cv_std"],
                **({"note": metrics["note"]} if "note" in metrics else {}),
            }
            for name, metrics in comparison.items()
        },
        "kmeans": {
            "silhouette_score": kmeans_result["silhouette_score"],
            "cluster_purity_proxy": kmeans_result["cluster_purity_proxy"],
        },
    }

    return summary, best_model, scaler, label_encoder, df


def save_artifacts(
    model,
    scaler,
    label_encoder,
    crop_profiles: dict,
    comparison_summary: dict,
    kmeans_model=None,
) -> None:
    """Persist trained models and evaluation metadata."""
    MODELS_DIR.mkdir(exist_ok=True)

    joblib.dump(model, MODELS_DIR / "crop_model.pkl")
    joblib.dump(scaler, MODELS_DIR / "scaler.pkl")
    joblib.dump(label_encoder, MODELS_DIR / "label_encoder.pkl")
    joblib.dump(crop_profiles, MODELS_DIR / "crop_profiles.pkl")
    joblib.dump(FEATURE_COLUMNS, MODELS_DIR / "feature_columns.pkl")
    joblib.dump(comparison_summary, MODELS_DIR / "model_comparison.pkl")

    if kmeans_model is not None:
        joblib.dump(kmeans_model, MODELS_DIR / "kmeans_model.pkl")
