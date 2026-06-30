"""Data preprocessing and cleaning for OptiCrop."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler

from utils.data_loader import FEATURE_COLUMNS, load_dataset


def clean_dataset(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Load dataset, handle missing values, and remove invalid rows."""
    df = (df if df is not None else load_dataset()).copy()

    for col in FEATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=FEATURE_COLUMNS + ["label"])
    df["label"] = df["label"].astype(str).str.strip().str.lower()

    for col in FEATURE_COLUMNS:
        q1, q3 = df[col].quantile(0.01), df[col].quantile(0.99)
        df = df[(df[col] >= q1) & (df[col] <= q3)]

    return df.reset_index(drop=True)


def encode_labels(y: pd.Series) -> tuple[np.ndarray, LabelEncoder]:
    """Encode crop labels for supervised learning."""
    encoder = LabelEncoder()
    encoded = encoder.fit_transform(y)
    return encoded, encoder


def scale_features(
    X: pd.DataFrame | np.ndarray,
    scaler: StandardScaler | None = None,
    fit: bool = True,
) -> tuple[np.ndarray, StandardScaler]:
    """Standardize feature columns for distance-based models."""
    if scaler is None:
        scaler = StandardScaler()

    if fit:
        scaled = scaler.fit_transform(X)
    else:
        scaled = scaler.transform(X)

    return scaled, scaler


def prepare_training_data(
    df: pd.DataFrame | None = None,
) -> tuple[np.ndarray, np.ndarray, StandardScaler, LabelEncoder, pd.DataFrame]:
    """Full preprocessing pipeline for model training."""
    df = clean_dataset(df)
    X = df[FEATURE_COLUMNS]
    y = df["label"]

    y_encoded, label_encoder = encode_labels(y)
    X_scaled, scaler = scale_features(X, fit=True)

    return X_scaled, y_encoded, scaler, label_encoder, df


def validate_input(data: dict) -> dict:
    """Validate and normalize user input for prediction."""
    field_map = {
        "n": "N",
        "nitrogen": "N",
        "p": "P",
        "phosphorus": "P",
        "phosphorous": "P",
        "k": "K",
        "potassium": "K",
        "temperature": "temperature",
        "temp": "temperature",
        "humidity": "humidity",
        "ph": "ph",
        "ph_level": "ph",
        "rainfall": "rainfall",
        "rain": "rainfall",
    }

    parsed: dict[str, float] = {}
    for key, value in data.items():
        normalized = field_map.get(str(key).lower())
        if normalized and value is not None and str(value).strip() != "":
            parsed[normalized] = float(value)

    missing = [col for col in FEATURE_COLUMNS if col not in parsed]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")

    ranges = {
        "N": (0, 140),
        "P": (0, 145),
        "K": (0, 205),
        "temperature": (-5, 55),
        "humidity": (0, 100),
        "ph": (0, 14),
        "rainfall": (0, 600),
    }
    for col, (low, high) in ranges.items():
        value = parsed[col]
        if not low <= value <= high:
            raise ValueError(f"{col} must be between {low} and {high}.")

    return parsed
